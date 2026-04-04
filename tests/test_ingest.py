"""Tests for kb ingest — scanning raw/ for unprocessed content."""

from pathlib import Path
from datetime import datetime, timezone

from ohmyfeed.kb.ingest import scan_raw_items, scan_clipped_items, mark_as_ingested


def _write_raw_md(path: Path, title: str, url: str, source_type: str = "web") -> None:
    """Helper to write a minimal raw markdown file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'---\ntitle: "{title}"\nurl: {url}\n'
        f"source_url: {url}\nsource_type: {source_type}\n"
        f"fetched_at: 2026-04-04T12:00:00+00:00\n---\n\n# {title}\n\nContent.\n",
        encoding="utf-8",
    )


def test_scan_raw_items_finds_files(tmp_path):
    day_dir = tmp_path / "raw" / "2026-04-04"
    _write_raw_md(day_dir / "example.md", "Example", "https://example.com")
    _write_raw_md(day_dir / "other.md", "Other", "https://other.com")

    items = scan_raw_items(tmp_path / "raw", date_str="2026-04-04")
    assert len(items) == 2
    urls = {item["url"] for item in items}
    assert "https://example.com" in urls
    assert "https://other.com" in urls


def test_scan_raw_items_returns_frontmatter(tmp_path):
    day_dir = tmp_path / "raw" / "2026-04-04"
    _write_raw_md(day_dir / "post.md", "My Post", "https://post.com", "rss")

    items = scan_raw_items(tmp_path / "raw", date_str="2026-04-04")
    assert len(items) == 1
    assert items[0]["title"] == "My Post"
    assert items[0]["source_type"] == "rss"
    assert "body" in items[0]


def test_scan_raw_items_empty_dir(tmp_path):
    (tmp_path / "raw" / "2026-04-04").mkdir(parents=True)
    items = scan_raw_items(tmp_path / "raw", date_str="2026-04-04")
    assert items == []


def test_scan_clipped_items(tmp_path):
    clipped = tmp_path / "raw" / "clipped"
    _write_raw_md(clipped / "article.md", "Clipped Article", "https://article.com", "clipped")

    items = scan_clipped_items(tmp_path / "raw")
    assert len(items) == 1
    assert items[0]["title"] == "Clipped Article"


def test_scan_clipped_skips_ingested(tmp_path):
    clipped = tmp_path / "raw" / "clipped"
    clipped.mkdir(parents=True)
    # Write a file already marked as ingested
    (clipped / "done.md").write_text(
        '---\ntitle: "Done"\nurl: https://done.com\nsource_type: clipped\n'
        "ingested: true\nfetched_at: 2026-04-04T12:00:00+00:00\n---\n\nDone content.\n",
        encoding="utf-8",
    )
    items = scan_clipped_items(tmp_path / "raw")
    assert items == []


def test_mark_as_ingested(tmp_path):
    clipped = tmp_path / "raw" / "clipped"
    md_path = clipped / "article.md"
    _write_raw_md(md_path, "Article", "https://article.com", "clipped")

    mark_as_ingested(md_path)

    content = md_path.read_text(encoding="utf-8")
    assert "ingested: true" in content
