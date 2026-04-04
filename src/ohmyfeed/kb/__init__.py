"""Knowledge base subpackage.

kb/ is a pure-markdown Obsidian wiki managed directly by Claude Code.
This package provides scan utilities for the CLI and path constants.
"""

from ohmyfeed.kb.compiler import (
    KB_ROOT,
    WIKI_DIR,
    ITEMS_DIR,
    TOPICS_DIR,
    SOURCES_DIR,
    NOTES_DIR,
    DAILY_DIR,
)
from ohmyfeed.kb.ingest import scan_raw_items, scan_clipped_items, mark_as_ingested

__all__ = [
    "KB_ROOT", "WIKI_DIR", "ITEMS_DIR", "TOPICS_DIR", "SOURCES_DIR",
    "NOTES_DIR", "DAILY_DIR",
    "scan_raw_items", "scan_clipped_items", "mark_as_ingested",
]
