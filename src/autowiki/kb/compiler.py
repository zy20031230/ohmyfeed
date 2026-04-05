"""Knowledge base path constants.

The kb/ directory is pure markdown managed directly by Claude Code.
This module only provides path constants for CLI scan utilities.
"""

from pathlib import Path

KB_ROOT = Path("kb")
WIKI_DIR = KB_ROOT / "wiki"
ITEMS_DIR = WIKI_DIR / "items"
TOPICS_DIR = WIKI_DIR / "topics"
SOURCES_DIR = WIKI_DIR / "sources"
NOTES_DIR = KB_ROOT / "notes"
DAILY_DIR = KB_ROOT / "daily"
WIKI_INDEX = WIKI_DIR / "_index.md"
KB_INDEX = KB_ROOT / "_index.md"
