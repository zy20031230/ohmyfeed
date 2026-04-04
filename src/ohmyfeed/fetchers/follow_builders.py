"""Fetcher for follow-builders — calls Node.js CLI and converts JSON to FetchedItems."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ohmyfeed.models import FeedSource, FetchedItem, SourceType


VENDOR_DIR = Path(__file__).resolve().parent.parent.parent.parent / "vendor" / "follow-builders"
SCRIPT_PATH = VENDOR_DIR / "scripts" / "prepare-digest.js"


def fetch_follow_builders(
    vendor_dir: Optional[Path] = None,
) -> list[FetchedItem]:
    """Run follow-builders prepare-digest.js and return parsed items.

    Args:
        vendor_dir: Override path to the follow-builders repo (for testing).

    Returns:
        List of FetchedItem from all three feeds (X, podcasts, blogs).
    """
    vdir = vendor_dir or VENDOR_DIR
    script = vdir / "scripts" / "prepare-digest.js"

    if not script.exists():
        raise FileNotFoundError(
            f"follow-builders not found at {vdir}. "
            "Run: git submodule update --init"
        )

    # Ensure node_modules installed
    node_modules = vdir / "scripts" / "node_modules"
    if not node_modules.exists():
        print("[follow-builders] Installing dependencies...")
        subprocess.run(
            ["npm", "install"],
            cwd=str(vdir / "scripts"),
            check=True,
            capture_output=True,
        )

    # Run the script
    result = subprocess.run(
        ["node", str(script)],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=str(vdir),
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"follow-builders failed ({result.returncode}): {result.stderr[:500]}"
        )

    data = json.loads(result.stdout)
    if data.get("status") != "ok":
        raise RuntimeError(f"follow-builders error: {data.get('message', 'unknown')}")

    return parse_follow_builders_json(data)


def parse_follow_builders_json(data: dict) -> list[FetchedItem]:
    """Parse the JSON output from prepare-digest.js into FetchedItems."""
    items: list[FetchedItem] = []

    # X/Twitter posts
    for builder in data.get("x", []):
        for tweet in builder.get("tweets", []):
            items.append(_tweet_to_item(builder, tweet))

    # Podcasts
    for podcast in data.get("podcasts", []):
        items.append(_podcast_to_item(podcast))

    # Blogs
    for blog in data.get("blogs", []):
        items.append(_blog_to_item(blog))

    return items


def _tweet_to_item(builder: dict, tweet: dict) -> FetchedItem:
    """Convert a single tweet from follow-builders JSON to FetchedItem."""
    name = builder.get("name", builder.get("handle", "unknown"))
    handle = builder.get("handle", "")
    text = tweet.get("text", "")

    title = f"{name} (@{handle}): {text[:80]}{'...' if len(text) > 80 else ''}"

    content_lines = [
        text,
        "",
        f"**Likes**: {tweet.get('likes', 0)} | "
        f"**Retweets**: {tweet.get('retweets', 0)} | "
        f"**Replies**: {tweet.get('replies', 0)}",
    ]
    if tweet.get("isQuote") and tweet.get("quotedTweetId"):
        content_lines.append(f"Quote of: https://x.com/i/status/{tweet['quotedTweetId']}")

    return FetchedItem(
        url=tweet.get("url", f"https://x.com/{handle}/status/{tweet.get('id', '')}"),
        title=title,
        source_url=f"https://x.com/{handle}",
        source_note=f"AI builder: {name}" + (f" — {builder.get('bio', '')}" if builder.get("bio") else ""),
        content="\n".join(content_lines),
        source_type=SourceType.FOLLOW_BUILDERS,
        fetched_at=_parse_iso(tweet.get("createdAt", "")),
    )


def _podcast_to_item(podcast: dict) -> FetchedItem:
    """Convert a podcast episode from follow-builders JSON to FetchedItem."""
    name = podcast.get("name", "Unknown Podcast")
    title = f"{name}: {podcast.get('title', 'Untitled')}"
    transcript = podcast.get("transcript", "")

    # Truncate very long transcripts for the raw markdown (full version in JSON)
    if len(transcript) > 5000:
        content = transcript[:5000] + "\n\n[transcript truncated]"
    else:
        content = transcript

    return FetchedItem(
        url=podcast.get("url", ""),
        title=title,
        source_url=podcast.get("url", ""),
        source_note=f"Podcast: {name}",
        content=content,
        source_type=SourceType.FOLLOW_BUILDERS,
        fetched_at=_parse_iso(podcast.get("publishedAt", "")),
    )


def _blog_to_item(blog: dict) -> FetchedItem:
    """Convert a blog post from follow-builders JSON to FetchedItem."""
    name = blog.get("name", "Unknown Blog")
    title = f"{name}: {blog.get('title', 'Untitled')}"

    return FetchedItem(
        url=blog.get("url", ""),
        title=title,
        source_url=blog.get("url", ""),
        source_note=f"Blog: {name}",
        content=blog.get("content", ""),
        source_type=SourceType.FOLLOW_BUILDERS,
        fetched_at=_parse_iso(blog.get("publishedAt", "")),
    )


def _parse_iso(iso_str: str) -> datetime:
    """Parse ISO datetime string, fallback to now() on failure."""
    if not iso_str:
        return datetime.now(timezone.utc)
    try:
        return datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return datetime.now(timezone.utc)
