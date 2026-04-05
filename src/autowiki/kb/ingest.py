"""Ingest module — scans raw/ directory for unprocessed content.

Reads markdown files with YAML frontmatter from:
- raw/YYYY-MM-DD/*.md  (auto-fetched content)
- raw/clipped/*.md     (Web Clipper inbox)

Returns parsed frontmatter + body dicts for the kb compiler to process.
"""

from __future__ import annotations

from pathlib import Path

import yaml


def scan_raw_items(raw_dir: Path, date_str: str) -> list[dict]:
    """Scan raw/YYYY-MM-DD/ for all markdown files.

    Args:
        raw_dir: Path to the raw/ directory.
        date_str: Date string like "2026-04-04".

    Returns:
        List of dicts with frontmatter fields + "body" + "file_path".
    """
    day_dir = raw_dir / date_str
    if not day_dir.exists():
        return []

    items = []
    for md_file in sorted(day_dir.glob("*.md")):
        parsed = _parse_raw_file(md_file)
        if parsed:
            items.append(parsed)
    return items


def scan_clipped_items(raw_dir: Path) -> list[dict]:
    """Scan raw/clipped/ for un-ingested markdown files.

    Skips files that already have `ingested: true` in frontmatter.

    Args:
        raw_dir: Path to the raw/ directory.

    Returns:
        List of dicts with frontmatter fields + "body" + "file_path".
    """
    clipped_dir = raw_dir / "clipped"
    if not clipped_dir.exists():
        return []

    items = []
    for md_file in sorted(clipped_dir.glob("*.md")):
        parsed = _parse_raw_file(md_file)
        if parsed and not parsed.get("ingested"):
            items.append(parsed)
    return items


def mark_as_ingested(file_path: Path) -> None:
    """Add `ingested: true` to a raw markdown file's frontmatter."""
    text = file_path.read_text(encoding="utf-8")

    if not text.startswith("---"):
        return

    end = text.find("---", 3)
    if end == -1:
        return

    fm_block = text[3:end]
    rest = text[end:]  # includes the closing ---

    # Insert ingested: true before closing ---
    new_fm = fm_block.rstrip() + "\ningested: true\n"
    file_path.write_text("---" + new_fm + rest, encoding="utf-8")


def _parse_raw_file(file_path: Path) -> dict | None:
    """Parse a raw markdown file into a dict of frontmatter + body."""
    try:
        text = file_path.read_text(encoding="utf-8")
    except Exception:
        return None

    if not text.startswith("---"):
        return None

    end = text.find("---", 3)
    if end == -1:
        return None

    fm_text = text[3:end]
    body = text[end + 3:].strip()

    try:
        fm = yaml.safe_load(fm_text) or {}
    except yaml.YAMLError:
        fm = {}

    if not isinstance(fm, dict):
        return None

    fm["body"] = body
    fm["file_path"] = str(file_path)
    return fm
