"""Fetch papers from arxiv via papers.cool listing + arxiv API for full metadata."""

from __future__ import annotations

import os
import re
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Optional
from urllib.request import urlopen, Request
from urllib.parse import urlparse

from ohmyfeed.models import FeedSource, FetchedItem, SourceType


ARXIV_API = "https://export.arxiv.org/api/query"
BATCH_SIZE = 20  # arxiv API allows up to ~200, but be polite


def is_papers_cool_url(url: str) -> bool:
    """Check if URL is a papers.cool arxiv listing."""
    parsed = urlparse(url)
    return (parsed.hostname or "").endswith("papers.cool") and "/arxiv/" in parsed.path


def _fetch_url(url: str, timeout: int = 30) -> str:
    """Fetch URL content using curl (reliable proxy support via env vars)."""
    result = subprocess.run(
        ["curl", "-s", "--max-time", str(timeout), url],
        capture_output=True,
        text=True,
        timeout=timeout + 5,
    )
    if result.returncode != 0:
        raise RuntimeError(f"curl failed ({result.returncode}): {result.stderr[:200]}")
    return result.stdout


def extract_paper_ids(html: str) -> list[str]:
    """Extract arxiv paper IDs from papers.cool HTML."""
    return re.findall(r'id="(\d{4}\.\d{4,5})"', html)


def fetch_arxiv_metadata(paper_ids: list[str]) -> list[dict]:
    """Fetch metadata for papers via arxiv Atom API. Returns list of dicts."""
    results = []
    # Process in batches
    for i in range(0, len(paper_ids), BATCH_SIZE):
        batch = paper_ids[i : i + BATCH_SIZE]
        id_list = ",".join(batch)
        api_url = f"{ARXIV_API}?id_list={id_list}&max_results={len(batch)}"

        xml_data = _fetch_url(api_url, timeout=30)
        results.extend(_parse_atom_feed(xml_data))

    return results


def _parse_atom_feed(xml_data: str) -> list[dict]:
    """Parse arxiv Atom API response into structured dicts."""
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "arxiv": "http://arxiv.org/schemas/atom",
    }
    root = ET.fromstring(xml_data)
    papers = []

    for entry in root.findall("atom:entry", ns):
        paper_id_raw = entry.findtext("atom:id", "", ns)
        # Extract clean ID: "http://arxiv.org/abs/2604.02174v1" -> "2604.02174"
        paper_id = re.search(r"(\d{4}\.\d{4,5})", paper_id_raw)
        if not paper_id:
            continue
        paper_id = paper_id.group(1)

        title = entry.findtext("atom:title", "", ns).strip().replace("\n", " ")
        summary = entry.findtext("atom:summary", "", ns).strip()
        published = entry.findtext("atom:published", "", ns)
        updated = entry.findtext("atom:updated", "", ns)

        authors = [
            a.findtext("atom:name", "", ns)
            for a in entry.findall("atom:author", ns)
        ]

        categories = [
            c.get("term", "")
            for c in entry.findall("atom:category", ns)
        ]

        # PDF link
        pdf_link = ""
        for link in entry.findall("atom:link", ns):
            if link.get("title") == "pdf":
                pdf_link = link.get("href", "")

        # arxiv comment (e.g. "8 pages, 3 figures")
        comment = entry.findtext("arxiv:comment", "", ns)

        papers.append(
            {
                "id": paper_id,
                "title": title,
                "authors": authors,
                "summary": summary,
                "categories": categories,
                "published": published,
                "updated": updated,
                "pdf_url": pdf_link,
                "abs_url": f"https://arxiv.org/abs/{paper_id}",
                "comment": comment or "",
            }
        )

    return papers


def fetch_papers_cool(
    source: FeedSource, max_papers: Optional[int] = None
) -> list[FetchedItem]:
    """Fetch papers from papers.cool page, enrich via arxiv API.

    Returns one FetchedItem per paper, with full metadata in content.
    """
    print(f"  → Fetching paper list from {source.url}")
    html = _fetch_url(source.url)
    paper_ids = extract_paper_ids(html)

    if not paper_ids:
        print("  → No paper IDs found in page")
        return []

    total = len(paper_ids)
    if max_papers:
        paper_ids = paper_ids[:max_papers]
    print(f"  → Found {total} papers, fetching metadata for {len(paper_ids)} via arxiv API")

    papers = fetch_arxiv_metadata(paper_ids)
    print(f"  → Got metadata for {len(papers)} papers")

    items = []
    for p in papers:
        authors_str = ", ".join(p["authors"][:5])
        if len(p["authors"]) > 5:
            authors_str += f" et al. ({len(p['authors'])} authors)"
        categories_str = ", ".join(p["categories"])

        content_lines = [
            f"**Authors**: {authors_str}",
            f"**Categories**: {categories_str}",
            "",
            f"## Abstract",
            "",
            p["summary"],
            "",
            f"**PDF**: {p['pdf_url']}",
        ]
        if p["comment"]:
            content_lines.append(f"**Comment**: {p['comment']}")

        item = FetchedItem(
            url=p["abs_url"],
            title=p["title"],
            source_url=source.url,
            source_note=source.note,
            content="\n".join(content_lines),
            source_type=SourceType.ARXIV,
            fetched_at=datetime.now(timezone.utc),
            images=[],
            screenshot=None,
            outlinks=[p["pdf_url"]] if p["pdf_url"] else [],
        )
        items.append(item)

    return items
