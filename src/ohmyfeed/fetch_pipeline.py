"""Fetch pipeline: orchestrates discovery -> fetch -> extract -> save."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from ohmyfeed.config import FeedsConfig
from ohmyfeed.discovery import detect_source_type
from ohmyfeed.fetchers.rss import fetch_rss
from ohmyfeed.fetchers.browser import fetch_page_sync
from ohmyfeed.fetchers.deep import deep_fetch_page_sync
from ohmyfeed.fetchers.arxiv import fetch_papers_cool
from ohmyfeed.fetchers.follow_builders import fetch_follow_builders
from ohmyfeed.models import FeedSource, FetchedItem, FetchResult, SourceType


def run_fetch_pipeline(
    config: FeedsConfig,
    data_dir: Path,
    date_str: str | None = None,
) -> FetchResult:
    """Run the full fetch pipeline for all configured sources."""
    if date_str is None:
        date_str = date.today().isoformat()

    assets_dir = data_dir / "raw" / date_str / "assets"
    all_items: list[FetchedItem] = []

    for source in config.sources:
        print(f"[ohmyfeed] Fetching: {source.url}")
        try:
            source_type = detect_source_type(source.url)
            items = _fetch_source(source, source_type, assets_dir)
            all_items.extend(items)
            print(f"  → Got {len(items)} items")
        except Exception as e:
            print(f"  → Error: {e}")

    # Follow-builders integration
    if config.follow_builders_enabled:
        print("[ohmyfeed] Fetching follow-builders feed...")
        try:
            fb_items = fetch_follow_builders()
            all_items.extend(fb_items)
            print(f"  → Got {len(fb_items)} items from follow-builders")
        except Exception as e:
            print(f"  → follow-builders error: {e}")

    result = FetchResult(date=date_str, items=all_items)

    # Save to JSON (legacy)
    json_dir = data_dir / "raw" / date_str
    json_dir.mkdir(parents=True, exist_ok=True)
    result.save_json(json_dir / "items.json")

    # Save each item as Markdown to raw/ vault directory
    # Group items by source to detect multi-item sources
    raw_vault_dir = Path("raw") / date_str
    raw_vault_dir.mkdir(parents=True, exist_ok=True)
    source_item_counts: dict[str, int] = {}
    for item in all_items:
        source_item_counts[item.source_slug] = source_item_counts.get(item.source_slug, 0) + 1

    for item in all_items:
        if source_item_counts[item.source_slug] > 1:
            # Multi-item source (e.g. arxiv): use item's own URL as slug
            md_path = raw_vault_dir / f"{item.item_slug}.md"
        else:
            # Single-item source: use source slug
            md_path = raw_vault_dir / f"{item.source_slug}.md"
        md_path.write_text(item.to_markdown(), encoding="utf-8")
        print(f"  → Saved raw: {md_path}")

    # Save metadata
    metadata = {
        "date": date_str,
        "sources_count": len(config.sources),
        "items_count": len(all_items),
        "interests": config.interests,
    }
    (json_dir / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2)
    )

    print(f"[ohmyfeed] Fetch complete: {len(all_items)} items from {len(config.sources)} sources")
    print(f"[ohmyfeed] Done. {len(all_items)} items saved to {json_dir / 'items.json'}")
    return result


def _fetch_source(
    source: FeedSource, source_type: SourceType, assets_dir: Path
) -> list[FetchedItem]:
    """Fetch a single source based on its detected type."""
    if source_type == SourceType.RSS:
        return fetch_rss(source)
    elif source_type == SourceType.ARXIV:
        return fetch_papers_cool(source)
    elif source.deep:
        # Deep fetch: follow outlinks from listing pages
        print(f"  [deep mode] max {source.deep_max} articles")
        return deep_fetch_page_sync(source, source_type, assets_dir)
    else:
        # Both WEB and SOCIAL use Playwright
        return fetch_page_sync(source, source_type, assets_dir)
