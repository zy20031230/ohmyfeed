"""Fetch pipeline: orchestrates discovery -> fetch -> extract -> save."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from ohmyfeed.config import FeedsConfig
from ohmyfeed.discovery import detect_source_type
from ohmyfeed.fetcher_rss import fetch_rss
from ohmyfeed.fetcher_browser import fetch_page_sync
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

    result = FetchResult(date=date_str, items=all_items)

    # Save to JSON
    output_dir = data_dir / "raw" / date_str
    output_dir.mkdir(parents=True, exist_ok=True)
    result.save_json(output_dir / "items.json")

    # Save metadata
    metadata = {
        "date": date_str,
        "sources_count": len(config.sources),
        "items_count": len(all_items),
        "interests": config.interests,
    }
    (output_dir / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2)
    )

    print(f"[ohmyfeed] Fetch complete: {len(all_items)} items from {len(config.sources)} sources")
    return result


def _fetch_source(
    source: FeedSource, source_type: SourceType, assets_dir: Path
) -> list[FetchedItem]:
    """Fetch a single source based on its detected type."""
    if source_type == SourceType.RSS:
        return fetch_rss(source)
    else:
        # Both WEB and SOCIAL use Playwright
        return fetch_page_sync(source, source_type, assets_dir)
