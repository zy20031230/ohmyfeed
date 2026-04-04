"""Knowledge base subpackage — compile raw content into Obsidian wiki."""

from ohmyfeed.kb.compiler import (
    ensure_item,
    update_topic,
    update_source,
    rebuild_index,
)
from ohmyfeed.kb.ingest import scan_raw_items, scan_clipped_items, mark_as_ingested

__all__ = [
    "ensure_item", "update_topic", "update_source", "rebuild_index",
    "scan_raw_items", "scan_clipped_items", "mark_as_ingested",
]
