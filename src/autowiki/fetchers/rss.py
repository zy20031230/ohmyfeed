"""RSS/Atom feed fetcher."""

from __future__ import annotations

from datetime import datetime, timezone

import feedparser

from autowiki.models import FeedSource, FetchedItem, SourceType


def fetch_rss(source: FeedSource) -> list[FetchedItem]:
    """Fetch and parse an RSS/Atom feed, return list of FetchedItems."""
    feed = feedparser.parse(source.url)
    items = []

    for entry in feed.entries:
        title = entry.get("title", "Untitled")
        link = entry.get("link", "")
        content = _extract_entry_content(entry)

        published = entry.get("published_parsed") or entry.get("updated_parsed")
        if published:
            fetched_at = datetime(*published[:6], tzinfo=timezone.utc)
        else:
            fetched_at = datetime.now(timezone.utc)

        # Collect outlinks from content (hrefs)
        outlinks = []
        summary_detail = entry.get("summary_detail", {})
        if summary_detail.get("type") == "text/html":
            outlinks = _extract_links_from_html(summary_detail.get("value", ""))

        items.append(
            FetchedItem(
                url=link,
                title=title,
                source_url=source.url,
                source_note=source.note,
                content=content,
                source_type=SourceType.RSS,
                fetched_at=fetched_at,
                outlinks=outlinks,
            )
        )

    return items


def _extract_entry_content(entry) -> str:
    """Extract the best available content from a feed entry."""
    # Try content field first (usually full text)
    if "content" in entry:
        for c in entry.content:
            if c.get("value"):
                return c["value"]

    # Fall back to summary/description
    return entry.get("summary", entry.get("description", ""))


def _extract_links_from_html(html: str) -> list[str]:
    """Extract href URLs from HTML string."""
    import re
    return re.findall(r'href=["\']([^"\']+)["\']', html)
