"""Knowledge base compiler — file I/O utilities for the kb/ vault directory.

The actual "intelligence" (what to save, how to tag, how to summarize) lives in
the /feed skill and is executed by Claude Code.  This module provides simple,
deterministic helpers for reading and writing Obsidian-compatible Markdown files
with YAML frontmatter.
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any, Optional


# ── paths ────────────────────────────────────────────────────────────────────

KB_ROOT = Path("kb")
ITEMS_DIR = KB_ROOT / "items"
TOPICS_DIR = KB_ROOT / "topics"
SOURCES_DIR = KB_ROOT / "sources"
DAILY_DIR = Path("daily")
INDEX_PATH = KB_ROOT / "_index.md"

ITEM_SUBDIRS = {
    "paper": ITEMS_DIR / "papers",
    "article": ITEMS_DIR / "articles",
    "news": ITEMS_DIR / "news",
}


def _ensure_dirs() -> None:
    """Create all kb directories if they don't exist."""
    for d in [TOPICS_DIR, SOURCES_DIR, DAILY_DIR, *ITEM_SUBDIRS.values()]:
        d.mkdir(parents=True, exist_ok=True)


# ── frontmatter helpers ──────────────────────────────────────────────────────

def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Split a markdown file into (frontmatter dict, body).

    Very lightweight — values are kept as raw strings.
    """
    if not text.startswith("---"):
        return {}, text

    end = text.find("---", 3)
    if end == -1:
        return {}, text

    fm_block = text[3:end].strip()
    body = text[end + 3:].lstrip("\n")

    fm: dict[str, str] = {}
    for line in fm_block.splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip().strip('"')

    return fm, body


def _render_frontmatter(fm: dict[str, Any]) -> str:
    """Render a dict as YAML frontmatter block."""
    lines = ["---"]
    for k, v in fm.items():
        if isinstance(v, list):
            lines.append(f"{k}: [{', '.join(str(x) for x in v)}]")
        elif isinstance(v, str) and ("\n" in v or ":" in v or '"' in v):
            lines.append(f'{k}: "{v}"')
        else:
            lines.append(f"{k}: {v}")
    lines.append("---")
    return "\n".join(lines)


# ── item operations ──────────────────────────────────────────────────────────

def ensure_item(
    slug: str,
    kind: str,
    frontmatter: dict[str, Any],
    body: str,
) -> Path:
    """Create or update a kb item file.

    Args:
        slug: filename without .md (e.g. "arxiv-2604.02174")
        kind: one of "paper", "article", "news"
        frontmatter: dict of YAML frontmatter fields
        body: markdown body content

    Returns:
        Path to the created/updated file.
    """
    _ensure_dirs()
    subdir = ITEM_SUBDIRS.get(kind, ITEMS_DIR / "news")
    path = subdir / f"{slug}.md"
    content = _render_frontmatter(frontmatter) + "\n\n" + body.strip() + "\n"
    path.write_text(content, encoding="utf-8")
    return path


# ── topic operations ─────────────────────────────────────────────────────────

def update_topic(
    topic_slug: str,
    display_name: str,
    new_items: list[str],
    description: str = "",
) -> Path:
    """Append new item links to a topic page, creating it if needed.

    Args:
        topic_slug: filename without .md (e.g. "ai-safety")
        display_name: human-readable name (e.g. "AI Safety")
        new_items: list of item slugs to link (e.g. ["arxiv-2604.02174"])
        description: optional topic description (only used on create)

    Returns:
        Path to the topic file.
    """
    _ensure_dirs()
    path = TOPICS_DIR / f"{topic_slug}.md"

    if path.exists():
        existing = path.read_text(encoding="utf-8")
        fm, body = _parse_frontmatter(existing)
        # Update date
        fm["updated"] = date.today().isoformat()
        # Update item count
        count = int(fm.get("item_count", "0"))
        fm["item_count"] = str(count + len(new_items))
    else:
        fm = {
            "topic": display_name,
            "created": date.today().isoformat(),
            "updated": date.today().isoformat(),
            "item_count": str(len(new_items)),
        }
        body = f"# {display_name}\n\n"
        if description:
            body += f"{description}\n\n"
        body += "## Recent Items\n\n"

    # Append new items before any "## Trend" section (or at end)
    trend_marker = "## Trend"
    if trend_marker in body:
        before, after = body.split(trend_marker, 1)
    else:
        before = body
        after = None

    for slug in new_items:
        link = f"- [[{slug}]] ({date.today().isoformat()})\n"
        if link not in before:
            before += link

    body = before + (f"{trend_marker}{after}" if after is not None else "")

    content = _render_frontmatter(fm) + "\n\n" + body.strip() + "\n"
    path.write_text(content, encoding="utf-8")
    return path


# ── source operations ────────────────────────────────────────────────────────

def update_source(
    source_slug: str,
    display_name: str,
    url: str,
    new_items: list[str],
    note: str = "",
) -> Path:
    """Append new item links to a source page, creating it if needed."""
    _ensure_dirs()
    path = SOURCES_DIR / f"{source_slug}.md"

    if path.exists():
        existing = path.read_text(encoding="utf-8")
        fm, body = _parse_frontmatter(existing)
        fm["updated"] = date.today().isoformat()
        count = int(fm.get("item_count", "0"))
        fm["item_count"] = str(count + len(new_items))
    else:
        fm = {
            "source": display_name,
            "url": url,
            "created": date.today().isoformat(),
            "updated": date.today().isoformat(),
            "item_count": str(len(new_items)),
        }
        body = f"# {display_name}\n\n"
        if note:
            body += f"> {note}\n\n"
        body += "## Items\n\n"

    for slug in new_items:
        link = f"- [[{slug}]] ({date.today().isoformat()})\n"
        if link not in body:
            body += link

    content = _render_frontmatter(fm) + "\n\n" + body.strip() + "\n"
    path.write_text(content, encoding="utf-8")
    return path


# ── index rebuild ────────────────────────────────────────────────────────────

def rebuild_index() -> Path:
    """Rebuild kb/_index.md from all existing items, topics, and sources."""
    _ensure_dirs()

    # Collect topics
    topics = sorted(TOPICS_DIR.glob("*.md"))
    # Collect sources
    sources = sorted(SOURCES_DIR.glob("*.md"))
    # Collect items (all subdirs)
    items = []
    for subdir in ITEM_SUBDIRS.values():
        items.extend(subdir.glob("*.md"))
    items.sort(key=lambda p: p.stat().st_mtime, reverse=True)

    lines = [
        "---",
        f"updated: {date.today().isoformat()}",
        "---",
        "",
        "# ohmyfeed Knowledge Base",
        "",
        "> Auto-maintained by Claude Code. Do not edit manually.",
        "",
        "## Topics",
        "",
    ]

    if topics:
        for t in topics:
            name = t.stem
            lines.append(f"- [[{name}]]")
    else:
        lines.append("*No topics yet*")

    lines += ["", "## Recent Items", ""]

    for item in items[:30]:  # show latest 30
        slug = item.stem
        fm, _ = _parse_frontmatter(item.read_text(encoding="utf-8"))
        title = fm.get("title", slug)
        lines.append(f"- [[{slug}|{title}]]")

    if not items:
        lines.append("*No items yet*")

    lines += ["", "## Sources", ""]

    if sources:
        for s in sources:
            name = s.stem
            lines.append(f"- [[{name}]]")
    else:
        lines.append("*No sources yet*")

    lines += [
        "",
        "## Stats",
        "",
        f"- Total items: {len(items)}",
        f"- Total topics: {len(topics)}",
        f"- Sources tracked: {len(sources)}",
        "",
    ]

    content = "\n".join(lines)
    INDEX_PATH.write_text(content, encoding="utf-8")
    return INDEX_PATH
