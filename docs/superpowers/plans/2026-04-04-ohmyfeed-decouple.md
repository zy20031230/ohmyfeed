# ohmyfeed Decouple Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Decouple ohmyfeed into two independent layers — web fetch (fetchers/) and knowledge base (kb/) — connected through the raw/ directory contract, with follow-builders integrated as a git submodule fetcher and Web Clipper support via an inbox directory.

**Architecture:** Existing fetcher_*.py files move into a `src/ohmyfeed/fetchers/` subpackage. Existing compiler.py moves into a `src/ohmyfeed/kb/` subpackage with a new ingest.py for scanning raw/. A new `fetchers/follow_builders.py` calls follow-builders' Node.js CLI and converts JSON output to standard raw markdown. Three Claude Code skills (/fetch, /kb, /feed) replace the single monolithic /feed skill.

**Tech Stack:** Python 3.13, uv, pytest, Node.js (for follow-builders submodule), Obsidian-compatible markdown, git submodules

---

## File Map

### Created

| File | Responsibility |
|------|----------------|
| `src/ohmyfeed/fetchers/__init__.py` | Re-exports for backward compatibility |

| `src/ohmyfeed/fetchers/browser.py` | Moved from `fetcher_browser.py` |
| `src/ohmyfeed/fetchers/rss.py` | Moved from `fetcher_rss.py` |
| `src/ohmyfeed/fetchers/arxiv.py` | Moved from `fetcher_arxiv.py` |
| `src/ohmyfeed/fetchers/follow_builders.py` | New: calls follow-builders CLI, converts JSON → raw markdown |
| `src/ohmyfeed/kb/__init__.py` | Re-exports for backward compatibility |
| `src/ohmyfeed/kb/compiler.py` | Moved from `compiler.py` |
| `src/ohmyfeed/kb/ingest.py` | New: scans raw/ and raw/clipped/, finds unprocessed items |
| `tests/test_follow_builders.py` | Tests for follow-builders JSON parsing |
| `tests/test_ingest.py` | Tests for kb ingest scanning |
| `.claude/skills/fetch.md` | /fetch skill definition |
| `.claude/skills/kb.md` | /kb skill definition |
| `raw/clipped/.gitkeep` | Web Clipper inbox directory |

### Modified

| File | What Changes |
|------|-------------|
| `src/ohmyfeed/models.py` | Add `FOLLOW_BUILDERS` and `CLIPPED` to `SourceType` enum |
| `src/ohmyfeed/fetch_pipeline.py` | Import from `fetchers/` subpackage, add follow-builders to pipeline |
| `src/ohmyfeed/cli.py` | Add `kb` subcommand |

| `.claude/skills/feed.md` | Rewrite as orchestrator: fetch → kb compile → kb digest |
| `.claude/skills/feed/SKILL.md` | Remove (replaced by split skills) |
| `.gitmodules` | New: follow-builders submodule |
| `feeds.yaml` | Add `follow_builders: enabled: true` section |
| `tests/test_fetch_pipeline.py` | Update imports to use `fetchers/` subpackage |
| `tests/test_models.py` | Add tests for new SourceType values |

### Deleted

| File | Reason |
|------|--------|
| `src/ohmyfeed/fetcher_browser.py` | Moved to `fetchers/browser.py` |
| `src/ohmyfeed/fetcher_rss.py` | Moved to `fetchers/rss.py` |
| `src/ohmyfeed/fetcher_arxiv.py` | Moved to `fetchers/arxiv.py` |
| `src/ohmyfeed/compiler.py` | Moved to `kb/compiler.py` |

---

### Task 1: Extend SourceType Enum

**Files:**
- Modify: `src/ohmyfeed/models.py:15-19`
- Test: `tests/test_models.py`

- [ ] **Step 1: Write the failing test**

Add to `tests/test_models.py`:

```python
def test_source_type_follow_builders():
    assert SourceType.FOLLOW_BUILDERS.value == "follow-builders"


def test_source_type_clipped():
    assert SourceType.CLIPPED.value == "clipped"


def test_fetched_item_follow_builders_roundtrip():
    item = FetchedItem(
        url="https://x.com/karpathy/status/123",
        title="Karpathy tweet",
        source_url="https://x.com/karpathy",
        source_note="AI builder",
        content="Some tweet content",
        source_type=SourceType.FOLLOW_BUILDERS,
        fetched_at=datetime(2026, 4, 4, tzinfo=timezone.utc),
    )
    d = item.to_dict()
    assert d["source_type"] == "follow-builders"
    restored = FetchedItem.from_dict(d)
    assert restored.source_type == SourceType.FOLLOW_BUILDERS
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/test_models.py::test_source_type_follow_builders tests/test_models.py::test_source_type_clipped tests/test_models.py::test_fetched_item_follow_builders_roundtrip -v`
Expected: FAIL — `SourceType` has no `FOLLOW_BUILDERS` or `CLIPPED` members

- [ ] **Step 3: Add new enum values**

In `src/ohmyfeed/models.py`, change the `SourceType` enum:

```python
class SourceType(Enum):
    RSS = "rss"
    SOCIAL = "social"
    WEB = "web"
    ARXIV = "arxiv"
    FOLLOW_BUILDERS = "follow-builders"
    CLIPPED = "clipped"
```

- [ ] **Step 4: Run all model tests to verify pass**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/test_models.py -v`
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add src/ohmyfeed/models.py tests/test_models.py
git commit -m "feat: add FOLLOW_BUILDERS and CLIPPED to SourceType enum"
```

---

### Task 2: Create fetchers/ Subpackage (Move Existing Fetchers)

**Files:**
- Create: `src/ohmyfeed/fetchers/__init__.py`
- Create: `src/ohmyfeed/fetchers/browser.py` (moved from `fetcher_browser.py`)
- Create: `src/ohmyfeed/fetchers/rss.py` (moved from `fetcher_rss.py`)
- Create: `src/ohmyfeed/fetchers/arxiv.py` (moved from `fetcher_arxiv.py`)
- Delete: `src/ohmyfeed/fetcher_browser.py`
- Delete: `src/ohmyfeed/fetcher_rss.py`
- Delete: `src/ohmyfeed/fetcher_arxiv.py`
- Modify: `src/ohmyfeed/fetch_pipeline.py:6-8`
- Modify: `tests/test_fetch_pipeline.py`
- Test: `tests/test_fetcher_rss.py`

- [ ] **Step 1: Create fetchers/ directory and move files**

```bash
cd /Users/zhangyi/ohmyfeed/src/ohmyfeed
mkdir -p fetchers
cp fetcher_browser.py fetchers/browser.py
cp fetcher_rss.py fetchers/rss.py
cp fetcher_arxiv.py fetchers/arxiv.py
```

- [ ] **Step 2: Create `fetchers/__init__.py` with re-exports**

Write `src/ohmyfeed/fetchers/__init__.py`:

```python
"""Fetcher subpackage — each module handles one source type."""

from ohmyfeed.fetchers.rss import fetch_rss
from ohmyfeed.fetchers.browser import fetch_page, fetch_page_sync
from ohmyfeed.fetchers.arxiv import fetch_papers_cool

__all__ = ["fetch_rss", "fetch_page", "fetch_page_sync", "fetch_papers_cool"]
```

- [ ] **Step 3: Update `fetch_pipeline.py` imports**

Change lines 6-8 in `src/ohmyfeed/fetch_pipeline.py` from:

```python
from ohmyfeed.fetcher_rss import fetch_rss
from ohmyfeed.fetcher_browser import fetch_page_sync
from ohmyfeed.fetcher_arxiv import fetch_papers_cool
```

to:

```python
from ohmyfeed.fetchers.rss import fetch_rss
from ohmyfeed.fetchers.browser import fetch_page_sync
from ohmyfeed.fetchers.arxiv import fetch_papers_cool
```

- [ ] **Step 4: Delete old fetcher files**

```bash
cd /Users/zhangyi/ohmyfeed/src/ohmyfeed
rm fetcher_browser.py fetcher_rss.py fetcher_arxiv.py
```

- [ ] **Step 5: Run all existing tests to verify nothing broke**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/ -v`
Expected: ALL PASS (the imports via `ohmyfeed.fetchers.*` work, and `test_fetch_pipeline.py` patches still work because the patched paths are in `fetch_pipeline` module namespace)

Note: `tests/test_fetch_pipeline.py` patches `ohmyfeed.fetch_pipeline.fetch_rss` etc. which are local names in `fetch_pipeline.py` — the patch targets don't change because they patch where the name is used, not where it's defined. So existing tests should pass without changes.

However, `tests/test_fetcher_rss.py` imports directly from `ohmyfeed.fetcher_rss`. Check and update if needed:

If it imports `from ohmyfeed.fetcher_rss import fetch_rss`, change to `from ohmyfeed.fetchers.rss import fetch_rss`.

- [ ] **Step 6: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add src/ohmyfeed/fetchers/ src/ohmyfeed/fetch_pipeline.py tests/
git rm src/ohmyfeed/fetcher_browser.py src/ohmyfeed/fetcher_rss.py src/ohmyfeed/fetcher_arxiv.py
git commit -m "refactor: move fetcher_*.py into fetchers/ subpackage"
```

---

### Task 3: Create kb/ Subpackage (Move compiler.py)

**Files:**
- Create: `src/ohmyfeed/kb/__init__.py`
- Create: `src/ohmyfeed/kb/compiler.py` (moved from `compiler.py`)
- Delete: `src/ohmyfeed/compiler.py`
- Modify: `.claude/skills/feed/SKILL.md` (update import paths in code examples)

- [ ] **Step 1: Create kb/ directory and move compiler.py**

```bash
cd /Users/zhangyi/ohmyfeed/src/ohmyfeed
mkdir -p kb
cp compiler.py kb/compiler.py
```

- [ ] **Step 2: Create `kb/__init__.py` with re-exports**

Write `src/ohmyfeed/kb/__init__.py`:

```python
"""Knowledge base subpackage — compile raw content into Obsidian wiki."""

from ohmyfeed.kb.compiler import (
    ensure_item,
    update_topic,
    update_source,
    rebuild_index,
)

__all__ = ["ensure_item", "update_topic", "update_source", "rebuild_index"]
```

- [ ] **Step 3: Delete old compiler.py**

```bash
rm /Users/zhangyi/ohmyfeed/src/ohmyfeed/compiler.py
```

- [ ] **Step 4: Verify the kb module imports work**

Run: `cd /Users/zhangyi/ohmyfeed && uv run python -c "from ohmyfeed.kb import ensure_item, rebuild_index; print('OK')"`
Expected: `OK`

- [ ] **Step 5: Run all tests**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/ -v`
Expected: ALL PASS

- [ ] **Step 6: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add src/ohmyfeed/kb/
git rm src/ohmyfeed/compiler.py
git commit -m "refactor: move compiler.py into kb/ subpackage"
```

---

### Task 4: Add follow-builders Git Submodule

**Files:**
- Create: `.gitmodules`
- Create: `vendor/follow-builders/` (submodule)

- [ ] **Step 1: Add the submodule**

```bash
cd /Users/zhangyi/ohmyfeed
git submodule add https://github.com/zarazhangrui/follow-builders.git vendor/follow-builders
```

- [ ] **Step 2: Install Node.js dependencies**

```bash
cd /Users/zhangyi/ohmyfeed/vendor/follow-builders/scripts
npm install
```

- [ ] **Step 3: Verify prepare-digest.js runs**

```bash
cd /Users/zhangyi/ohmyfeed
node vendor/follow-builders/scripts/prepare-digest.js 2>/dev/null | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['status'], '- podcasts:', d['stats']['podcastEpisodes'], 'tweets:', d['stats']['totalTweets'], 'blogs:', d['stats']['blogPosts'])"
```

Expected: `ok - podcasts: N tweets: N blogs: N` (numbers vary)

- [ ] **Step 4: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add .gitmodules vendor/follow-builders
git commit -m "feat: add follow-builders as git submodule"
```

---

### Task 5: Implement fetchers/follow_builders.py

**Files:**
- Create: `src/ohmyfeed/fetchers/follow_builders.py`
- Test: `tests/test_follow_builders.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_follow_builders.py`:

```python
"""Tests for follow-builders fetcher — JSON parsing and markdown conversion."""

import json
from datetime import datetime, timezone

from ohmyfeed.fetchers.follow_builders import (
    parse_follow_builders_json,
    _tweet_to_item,
    _podcast_to_item,
    _blog_to_item,
)
from ohmyfeed.models import SourceType


SAMPLE_OUTPUT = {
    "status": "ok",
    "generatedAt": "2026-04-04T06:00:00.000Z",
    "x": [
        {
            "source": "x",
            "name": "Andrej Karpathy",
            "handle": "karpathy",
            "bio": "AI researcher",
            "tweets": [
                {
                    "id": "123456",
                    "text": "Building LLM knowledge bases is underrated.",
                    "createdAt": "2026-04-04T01:00:00.000Z",
                    "url": "https://x.com/karpathy/status/123456",
                    "likes": 500,
                    "retweets": 100,
                    "replies": 30,
                    "isQuote": False,
                    "quotedTweetId": None,
                }
            ],
        }
    ],
    "podcasts": [
        {
            "source": "podcast",
            "name": "Latent Space",
            "title": "Episode about AI agents",
            "guid": "ep-001",
            "url": "https://www.youtube.com/@LatentSpacePod",
            "publishedAt": "2026-04-03T16:00:00.000Z",
            "transcript": "Speaker 1: Let me tell you about agents...",
        }
    ],
    "blogs": [
        {
            "source": "blog",
            "name": "Anthropic Engineering",
            "title": "How Claude thinks",
            "url": "https://www.anthropic.com/engineering/how-claude-thinks",
            "publishedAt": "2026-04-02T12:00:00.000Z",
            "content": "Claude uses a chain of thought approach...",
        }
    ],
    "stats": {
        "podcastEpisodes": 1,
        "xBuilders": 1,
        "totalTweets": 1,
        "blogPosts": 1,
    },
}


def test_parse_returns_all_items():
    items = parse_follow_builders_json(SAMPLE_OUTPUT)
    assert len(items) == 3  # 1 tweet + 1 podcast + 1 blog


def test_tweet_to_item():
    builder = SAMPLE_OUTPUT["x"][0]
    tweet = builder["tweets"][0]
    item = _tweet_to_item(builder, tweet)
    assert item.source_type == SourceType.FOLLOW_BUILDERS
    assert item.url == "https://x.com/karpathy/status/123456"
    assert "Karpathy" in item.title
    assert "knowledge bases" in item.content
    assert item.source_url == "https://x.com/karpathy"


def test_podcast_to_item():
    podcast = SAMPLE_OUTPUT["podcasts"][0]
    item = _podcast_to_item(podcast)
    assert item.source_type == SourceType.FOLLOW_BUILDERS
    assert "Latent Space" in item.title
    assert "agents" in item.content
    assert item.url == "https://www.youtube.com/@LatentSpacePod"


def test_blog_to_item():
    blog = SAMPLE_OUTPUT["blogs"][0]
    item = _blog_to_item(blog)
    assert item.source_type == SourceType.FOLLOW_BUILDERS
    assert "How Claude thinks" in item.title
    assert "chain of thought" in item.content
    assert item.url == "https://www.anthropic.com/engineering/how-claude-thinks"


def test_parse_handles_empty_feeds():
    empty = {"status": "ok", "x": [], "podcasts": [], "blogs": [], "stats": {}}
    items = parse_follow_builders_json(empty)
    assert items == []


def test_parse_handles_missing_keys():
    partial = {"status": "ok", "x": [], "stats": {}}
    items = parse_follow_builders_json(partial)
    assert items == []
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/test_follow_builders.py -v`
Expected: FAIL — module `ohmyfeed.fetchers.follow_builders` does not exist

- [ ] **Step 3: Implement follow_builders.py**

Create `src/ohmyfeed/fetchers/follow_builders.py`:

```python
"""Fetcher for follow-builders — calls Node.js CLI and converts JSON to FetchedItems."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ohmyfeed.models import FeedSource, FetchedItem, SourceType


VENDOR_DIR = Path(__file__).resolve().parent.parent.parent.parent / "vendor" / "follow-builders"
SCRIPT_PATH = VENDOR_DIR / "scripts" / "prepare-digest.js"


def fetch_follow_builders(
    vendor_dir: Optional[Path] = None,
) -> list[FetchedItem]:
    """Run follow-builders prepare-digest.js and return parsed items.

    Args:
        vendor_dir: Override path to the follow-builders repo (for testing).

    Returns:
        List of FetchedItem from all three feeds (X, podcasts, blogs).
    """
    vdir = vendor_dir or VENDOR_DIR
    script = vdir / "scripts" / "prepare-digest.js"

    if not script.exists():
        raise FileNotFoundError(
            f"follow-builders not found at {vdir}. "
            "Run: git submodule update --init"
        )

    # Ensure node_modules installed
    node_modules = vdir / "scripts" / "node_modules"
    if not node_modules.exists():
        print("[follow-builders] Installing dependencies...")
        subprocess.run(
            ["npm", "install"],
            cwd=str(vdir / "scripts"),
            check=True,
            capture_output=True,
        )

    # Run the script
    result = subprocess.run(
        ["node", str(script)],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=str(vdir),
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"follow-builders failed ({result.returncode}): {result.stderr[:500]}"
        )

    data = json.loads(result.stdout)
    if data.get("status") != "ok":
        raise RuntimeError(f"follow-builders error: {data.get('message', 'unknown')}")

    return parse_follow_builders_json(data)


def parse_follow_builders_json(data: dict) -> list[FetchedItem]:
    """Parse the JSON output from prepare-digest.js into FetchedItems."""
    items: list[FetchedItem] = []

    # X/Twitter posts
    for builder in data.get("x", []):
        for tweet in builder.get("tweets", []):
            items.append(_tweet_to_item(builder, tweet))

    # Podcasts
    for podcast in data.get("podcasts", []):
        items.append(_podcast_to_item(podcast))

    # Blogs
    for blog in data.get("blogs", []):
        items.append(_blog_to_item(blog))

    return items


def _tweet_to_item(builder: dict, tweet: dict) -> FetchedItem:
    """Convert a single tweet from follow-builders JSON to FetchedItem."""
    name = builder.get("name", builder.get("handle", "unknown"))
    handle = builder.get("handle", "")
    text = tweet.get("text", "")

    title = f"{name} (@{handle}): {text[:80]}{'...' if len(text) > 80 else ''}"

    content_lines = [
        text,
        "",
        f"**Likes**: {tweet.get('likes', 0)} | "
        f"**Retweets**: {tweet.get('retweets', 0)} | "
        f"**Replies**: {tweet.get('replies', 0)}",
    ]
    if tweet.get("isQuote") and tweet.get("quotedTweetId"):
        content_lines.append(f"Quote of: https://x.com/i/status/{tweet['quotedTweetId']}")

    return FetchedItem(
        url=tweet.get("url", f"https://x.com/{handle}/status/{tweet.get('id', '')}"),
        title=title,
        source_url=f"https://x.com/{handle}",
        source_note=f"AI builder: {name}" + (f" — {builder.get('bio', '')}" if builder.get("bio") else ""),
        content="\n".join(content_lines),
        source_type=SourceType.FOLLOW_BUILDERS,
        fetched_at=_parse_iso(tweet.get("createdAt", "")),
    )


def _podcast_to_item(podcast: dict) -> FetchedItem:
    """Convert a podcast episode from follow-builders JSON to FetchedItem."""
    name = podcast.get("name", "Unknown Podcast")
    title = f"{name}: {podcast.get('title', 'Untitled')}"
    transcript = podcast.get("transcript", "")

    # Truncate very long transcripts for the raw markdown (full version in JSON)
    if len(transcript) > 5000:
        content = transcript[:5000] + "\n\n[transcript truncated]"
    else:
        content = transcript

    return FetchedItem(
        url=podcast.get("url", ""),
        title=title,
        source_url=podcast.get("url", ""),
        source_note=f"Podcast: {name}",
        content=content,
        source_type=SourceType.FOLLOW_BUILDERS,
        fetched_at=_parse_iso(podcast.get("publishedAt", "")),
    )


def _blog_to_item(blog: dict) -> FetchedItem:
    """Convert a blog post from follow-builders JSON to FetchedItem."""
    name = blog.get("name", "Unknown Blog")
    title = f"{name}: {blog.get('title', 'Untitled')}"

    return FetchedItem(
        url=blog.get("url", ""),
        title=title,
        source_url=blog.get("url", ""),
        source_note=f"Blog: {name}",
        content=blog.get("content", ""),
        source_type=SourceType.FOLLOW_BUILDERS,
        fetched_at=_parse_iso(blog.get("publishedAt", "")),
    )


def _parse_iso(iso_str: str) -> datetime:
    """Parse ISO datetime string, fallback to now() on failure."""
    if not iso_str:
        return datetime.now(timezone.utc)
    try:
        return datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return datetime.now(timezone.utc)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/test_follow_builders.py -v`
Expected: ALL PASS

- [ ] **Step 5: Update `fetchers/__init__.py` to export follow_builders**

Add to `src/ohmyfeed/fetchers/__init__.py`:

```python
from ohmyfeed.fetchers.follow_builders import fetch_follow_builders

__all__ = ["fetch_rss", "fetch_page", "fetch_page_sync", "fetch_papers_cool", "fetch_follow_builders"]
```

- [ ] **Step 6: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add src/ohmyfeed/fetchers/follow_builders.py src/ohmyfeed/fetchers/__init__.py tests/test_follow_builders.py
git commit -m "feat: add follow-builders fetcher with JSON parsing"
```

---

### Task 6: Implement kb/ingest.py

**Files:**
- Create: `src/ohmyfeed/kb/ingest.py`
- Test: `tests/test_ingest.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_ingest.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/test_ingest.py -v`
Expected: FAIL — module `ohmyfeed.kb.ingest` does not exist

- [ ] **Step 3: Implement ingest.py**

Create `src/ohmyfeed/kb/ingest.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/test_ingest.py -v`
Expected: ALL PASS

- [ ] **Step 5: Update `kb/__init__.py` to export ingest functions**

Add to `src/ohmyfeed/kb/__init__.py`:

```python
from ohmyfeed.kb.ingest import scan_raw_items, scan_clipped_items, mark_as_ingested

__all__ = [
    "ensure_item", "update_topic", "update_source", "rebuild_index",
    "scan_raw_items", "scan_clipped_items", "mark_as_ingested",
]
```

- [ ] **Step 6: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add src/ohmyfeed/kb/ingest.py src/ohmyfeed/kb/__init__.py tests/test_ingest.py
git commit -m "feat: add kb ingest module for scanning raw/ and clipped/"
```

---

### Task 7: Integrate follow-builders into fetch_pipeline.py

**Files:**
- Modify: `src/ohmyfeed/fetch_pipeline.py`
- Modify: `src/ohmyfeed/config.py`
- Modify: `feeds.yaml`
- Test: `tests/test_fetch_pipeline.py`

- [ ] **Step 1: Add follow_builders config to feeds.yaml**

Append to `feeds.yaml`:

```yaml
follow_builders:
  enabled: true
```

- [ ] **Step 2: Update config.py to parse follow_builders section**

Add to the `FeedsConfig` dataclass in `src/ohmyfeed/config.py`:

```python
@dataclass
class FeedsConfig:
    sources: list[FeedSource] = field(default_factory=list)
    interests: list[str] = field(default_factory=list)
    follow_builders_enabled: bool = False
```

Update `load_feeds_config`:

```python
def load_feeds_config(path: Path) -> FeedsConfig:
    """Load feeds.yaml and return FeedsConfig."""
    raw = yaml.safe_load(path.read_text())
    sources = [FeedSource.from_dict(s) for s in raw.get("sources", [])]
    interests = raw.get("interests", []) or []
    fb = raw.get("follow_builders", {}) or {}
    fb_enabled = fb.get("enabled", False)
    return FeedsConfig(sources=sources, interests=interests, follow_builders_enabled=fb_enabled)
```

- [ ] **Step 3: Add follow-builders to fetch pipeline**

In `src/ohmyfeed/fetch_pipeline.py`, add import:

```python
from ohmyfeed.fetchers.follow_builders import fetch_follow_builders
```

In `run_fetch_pipeline`, after the source loop and before building `result`, add:

```python
    # Follow-builders integration
    if config.follow_builders_enabled:
        print("[ohmyfeed] Fetching follow-builders feed...")
        try:
            fb_items = fetch_follow_builders()
            all_items.extend(fb_items)
            print(f"  → Got {len(fb_items)} items from follow-builders")
        except Exception as e:
            print(f"  → follow-builders error: {e}")
```

- [ ] **Step 4: Add a test for follow-builders in pipeline**

Append to `tests/test_fetch_pipeline.py`:

```python
def test_pipeline_includes_follow_builders(tmp_path):
    config = FeedsConfig(
        sources=[],
        interests=["AI"],
        follow_builders_enabled=True,
    )

    fb_item = _make_item(
        "https://x.com/karpathy/status/123",
        "Karpathy tweet",
        SourceType.FOLLOW_BUILDERS,
    )

    with patch("ohmyfeed.fetch_pipeline.fetch_follow_builders") as mock_fb:
        mock_fb.return_value = [fb_item]
        result = run_fetch_pipeline(config, data_dir=tmp_path, date_str="2026-04-04")

    assert len(result.items) == 1
    assert result.items[0].source_type == SourceType.FOLLOW_BUILDERS


def test_pipeline_skips_follow_builders_when_disabled(tmp_path):
    config = FeedsConfig(
        sources=[],
        interests=[],
        follow_builders_enabled=False,
    )

    with patch("ohmyfeed.fetch_pipeline.fetch_follow_builders") as mock_fb:
        result = run_fetch_pipeline(config, data_dir=tmp_path, date_str="2026-04-04")

    mock_fb.assert_not_called()
    assert len(result.items) == 0
```

- [ ] **Step 5: Run all tests**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/ -v`
Expected: ALL PASS

- [ ] **Step 6: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add src/ohmyfeed/fetch_pipeline.py src/ohmyfeed/config.py feeds.yaml tests/test_fetch_pipeline.py
git commit -m "feat: integrate follow-builders into fetch pipeline"
```

---

### Task 8: Add kb Subcommand to CLI

**Files:**
- Modify: `src/ohmyfeed/cli.py`

- [ ] **Step 1: Add kb subcommand to cli.py**

Add after the `serve_parser` block in `cli.py`:

```python
    # kb command
    kb_parser = subparsers.add_parser("kb", help="Knowledge base operations")
    kb_sub = kb_parser.add_subparsers(dest="kb_command")

    kb_compile = kb_sub.add_parser("compile", help="Compile raw/ into kb/")
    kb_compile.add_argument(
        "--date", default=date.today().isoformat(), help="Date to compile (YYYY-MM-DD)"
    )

    kb_ingest = kb_sub.add_parser("ingest", help="Process clipped/ inbox")

    kb_rebuild = kb_sub.add_parser("rebuild-index", help="Rebuild kb/_index.md")
```

Update the command dispatch:

```python
    if args.command == "fetch":
        cmd_fetch(args)
    elif args.command == "serve":
        cmd_serve(args)
    elif args.command == "kb":
        cmd_kb(args)
    else:
        parser.print_help()
```

Add the handler:

```python
def cmd_kb(args):
    """Knowledge base operations."""
    if args.kb_command == "rebuild-index":
        from ohmyfeed.kb import rebuild_index
        path = rebuild_index()
        print(f"[ohmyfeed] Index rebuilt: {path}")
    elif args.kb_command == "compile":
        from ohmyfeed.kb.ingest import scan_raw_items, scan_clipped_items
        raw_dir = ROOT_DIR / "raw"
        items = scan_raw_items(raw_dir, date_str=args.date)
        clipped = scan_clipped_items(raw_dir)
        print(f"[ohmyfeed] Found {len(items)} raw items + {len(clipped)} clipped items to compile")
        # Note: The actual compilation is done by Claude (the LLM reads and processes)
        # This CLI just reports what's available
    elif args.kb_command == "ingest":
        from ohmyfeed.kb.ingest import scan_clipped_items
        raw_dir = ROOT_DIR / "raw"
        clipped = scan_clipped_items(raw_dir)
        print(f"[ohmyfeed] Found {len(clipped)} un-ingested clipped items")
        for item in clipped:
            print(f"  - {item.get('title', 'Untitled')} ({item.get('url', 'no url')})")
    else:
        print("Usage: ohmyfeed kb {compile|ingest|rebuild-index}")
```

- [ ] **Step 2: Verify the CLI works**

```bash
cd /Users/zhangyi/ohmyfeed && uv run ohmyfeed kb rebuild-index
```

Expected: `[ohmyfeed] Index rebuilt: kb/_index.md`

- [ ] **Step 3: Run all tests**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/ -v`
Expected: ALL PASS

- [ ] **Step 4: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add src/ohmyfeed/cli.py
git commit -m "feat: add kb subcommand to CLI"
```

---

### Task 9: Create Web Clipper Inbox Directory

**Files:**
- Create: `raw/clipped/.gitkeep`

- [ ] **Step 1: Create directory with .gitkeep**

```bash
mkdir -p /Users/zhangyi/ohmyfeed/raw/clipped
touch /Users/zhangyi/ohmyfeed/raw/clipped/.gitkeep
```

- [ ] **Step 2: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add raw/clipped/.gitkeep
git commit -m "feat: add raw/clipped/ inbox directory for Web Clipper"
```

---

### Task 10: Write /fetch Skill Definition

**Files:**
- Create: `.claude/skills/fetch.md`

- [ ] **Step 1: Write the skill file**

Create `.claude/skills/fetch.md`:

```markdown
---
name: fetch
description: "Web information collector — fetch content from all configured sources into raw/"
---

# /fetch — Web Information Collector

You are running the ohmyfeed fetch layer. This collects content from all configured sources and saves raw markdown to `raw/YYYY-MM-DD/`.

## Available Commands

### `/fetch` (no args) — Fetch all sources

1. Run the fetch pipeline:
   ```bash
   uv run ohmyfeed fetch
   ```

2. If follow-builders is enabled in `feeds.yaml`, the pipeline automatically calls follow-builders too.

3. Check output:
   ```bash
   ls raw/YYYY-MM-DD/
   ```

4. Print a brief summary of what was fetched (count by source type).

Replace YYYY-MM-DD with today's actual date.

### `/fetch add <URL>` — Add a new source

1. Read `feeds.yaml`
2. Add the new source with the URL. Ask the user for a brief note.
3. Write updated `feeds.yaml`
4. Commit the change

### `/fetch sources` — List current sources

1. Read `feeds.yaml` and print all sources with their notes
2. Show whether follow-builders is enabled

### `/fetch explore` — Discover new sources

1. Read `profiles/` and `feeds.yaml`
2. Read `prompts/discover.md`
3. Based on user interests, suggest 3-5 new sources
4. If user approves any, add them to `feeds.yaml`

## Important Notes

- Always use `uv run` to execute Python commands
- The fetch step uses Playwright headless browser for web/social sources
- Arxiv papers are fetched via papers.cool listing + arxiv API
- follow-builders uses Node.js — requires `vendor/follow-builders/` submodule
- Replace YYYY-MM-DD with today's actual date
- This skill ONLY writes to `raw/`. It does NOT touch `kb/` or `daily/`.
```

- [ ] **Step 2: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add .claude/skills/fetch.md
git commit -m "feat: add /fetch skill definition"
```

---

### Task 11: Write /kb Skill Definition

**Files:**
- Create: `.claude/skills/kb.md`

- [ ] **Step 1: Write the skill file**

Create `.claude/skills/kb.md`:

```markdown
---
name: kb
description: "Knowledge base manager — compile raw content into Obsidian wiki and generate daily digests"
---

# /kb — Knowledge Base Manager

You are running the ohmyfeed knowledge base layer. This reads raw content from `raw/` and compiles it into the Obsidian-compatible `kb/` wiki, then generates daily digests to `daily/`.

## Available Commands

### `/kb compile` — Compile today's raw content into the knowledge base

#### Phase 1: Scan

1. Read what's available:
   ```bash
   uv run ohmyfeed kb compile --date YYYY-MM-DD
   ```
   This reports how many raw items and clipped items are ready.

2. Read the raw files from `raw/YYYY-MM-DD/` (all .md files).

3. Also check for clipped content:
   ```bash
   uv run ohmyfeed kb ingest
   ```

4. Read the user profile from `profiles/` directory.

5. Read the interests from `feeds.yaml`.

#### Phase 2: Compile to Knowledge Base

This is the core step — YOU are the compiler. For each source's content:

6. **Filter**: Based on user interests in `feeds.yaml` and `profiles/`, decide which items are worth saving. For arxiv papers, select ~10 most relevant. For blogs/news, save notable items. For follow-builders content, pick the most insightful tweets, podcast highlights, and blog posts.

7. **Create item files**: For each selected item, run:
   ```bash
   uv run python -c "
   from ohmyfeed.kb import ensure_item
   ensure_item(
       slug='SLUG',
       kind='KIND',           # 'paper', 'article', or 'news'
       frontmatter=DICT,
       body='''BODY'''
   )
   "
   ```

   Item frontmatter format:
   ```yaml
   title: "Paper/article title"
   date: YYYY-MM-DD
   source: source-name
   url: https://...
   tags: [tag1, tag2, tag3]
   topics: ["[[topic-slug]]", "[[topic-slug2]]"]
   ```

   Item body should include:
   - A concise summary (2-3 sentences) in the reader's language preference
   - Key findings / takeaways
   - For papers: authors, abstract, categories
   - For follow-builders tweets: original text, engagement stats
   - For follow-builders podcasts: key quotes, topics discussed
   - A `## Related` section with `[[double-links]]` to related items and topics

8. **Mark clipped items as ingested**: For items from `raw/clipped/`:
   ```bash
   uv run python -c "
   from ohmyfeed.kb import mark_as_ingested
   from pathlib import Path
   mark_as_ingested(Path('raw/clipped/FILENAME.md'))
   "
   ```

9. **Update topic files**: For each topic referenced by new items:
   ```bash
   uv run python -c "
   from ohmyfeed.kb import update_topic
   update_topic('TOPIC-SLUG', 'Display Name', ['item-slug-1', 'item-slug-2'], 'optional description')
   "
   ```

10. **Update source files**: For each source that had new items:
    ```bash
    uv run python -c "
    from ohmyfeed.kb import update_source
    update_source('SOURCE-SLUG', 'Display Name', 'https://url', ['item-slug-1'], 'note')
    "
    ```

11. **Rebuild index**:
    ```bash
    uv run ohmyfeed kb rebuild-index
    ```

### `/kb digest` — Generate today's daily digest

12. Generate the daily digest as `daily/YYYY-MM-DD.md`. The digest should:
    - Link to kb items using `[[slug]]` or `[[slug|display text]]`
    - Follow this structure:
      - 🔴 重点关注 (2-5 high-priority items)
      - 📰 今日摘要 (all items grouped by category)
      - 🔗 值得跟进的外链
      - 💡 深度洞察
      - 📎 引用源 (linking to `[[source-slug]]`)

13. Commit all changes:
    ```bash
    git add raw/ kb/ daily/
    git commit -m "digest: YYYY-MM-DD daily feed"
    ```

14. Print a brief terminal summary of the top items.

### `/kb ingest` — Process Web Clipper inbox only

1. Scan `raw/clipped/` for un-ingested items:
   ```bash
   uv run ohmyfeed kb ingest
   ```

2. For each un-ingested clip, follow the same compile flow as above (steps 6-11).

### `/kb search <query>` — Search the knowledge base

1. Use grep/glob to search across `kb/` for matching content
2. Present results with links to relevant items and topics
3. If the kb is large, read `kb/_index.md` first for an overview

### `/kb lint` — Health check the knowledge base

1. Scan `kb/items/` for orphaned items (no topic links)
2. Scan `kb/topics/` for stale topics (no recent items)
3. Check for broken `[[links]]`
4. Suggest improvements

## Important Notes

- Always use `uv run` to execute Python commands
- YOU (Claude) are the AI engine — you read raw data, decide what's important, write summaries, and maintain the knowledge base
- Replace YYYY-MM-DD with today's actual date
- The entire project root is an Obsidian vault — all `[[links]]` should work in Obsidian
- Use `[[slug]]` for links within kb/, and `[[slug|Display Text]]` for readable labels
- Prefer Chinese for summaries and insights; keep technical terms and titles in English
- The kb/ directory is YOUR domain — maintain it carefully
- This skill ONLY reads from `raw/` and writes to `kb/` and `daily/`. It does NOT fetch.
```

- [ ] **Step 2: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add .claude/skills/kb.md
git commit -m "feat: add /kb skill definition"
```

---

### Task 12: Rewrite /feed Skill as Orchestrator

**Files:**
- Modify: `.claude/skills/feed.md`
- Delete: `.claude/skills/feed/SKILL.md`

- [ ] **Step 1: Rewrite feed.md as orchestrator**

Replace `.claude/skills/feed.md` with:

```markdown
---
name: feed
description: "Personal intelligent feed aggregation — fetch, compile knowledge base, and generate daily digests"
---

# /feed — ohmyfeed Daily Pipeline

You are running the ohmyfeed system. This is the orchestrator that chains the fetch and kb layers together.

## Available Commands

### `/feed` (no args) — Full pipeline: fetch → compile → digest

This runs the complete daily pipeline in sequence:

**Step 1: Fetch** (invoke /fetch)
```bash
uv run ohmyfeed fetch
```
Wait for completion. Check output:
```bash
ls raw/YYYY-MM-DD/ | wc -l
```

**Step 2: Compile** (invoke /kb compile)
Read raw data, user profile, and interests. Then compile to kb/ following the /kb skill instructions for Phase 2.

**Step 3: Digest** (invoke /kb digest)
Generate daily digest to `daily/YYYY-MM-DD.md` following the /kb skill instructions.

**Step 4: Commit**
```bash
git add raw/ kb/ daily/
git commit -m "digest: YYYY-MM-DD daily feed"
```

**Step 5: Summary**
Print a brief terminal summary of the top items.

Replace YYYY-MM-DD with today's actual date.

### `/feed add <URL>` — Add a new source

Delegates to /fetch: add the URL to feeds.yaml.

### `/feed sources` — List current sources

Delegates to /fetch: show all sources.

### `/feed explore` — Discover new sources

Delegates to /fetch: suggest new sources.

### `/feed profile` — View/edit profile

1. List all files in `profiles/`
2. Ask user what they want to change
3. Edit the relevant profile file

### `/feed search <query>` — Search knowledge base

Delegates to /kb: search across kb/.

### `/feed lint` — Health check

Delegates to /kb: run kb health check.

## Important Notes

- Always use `uv run` to execute Python commands
- The fetch layer writes to `raw/`, the kb layer reads from `raw/` and writes to `kb/` and `daily/`
- Replace YYYY-MM-DD with today's actual date
- The entire project root is an Obsidian vault
```

- [ ] **Step 2: Remove the old SKILL.md**

```bash
rm /Users/zhangyi/ohmyfeed/.claude/skills/feed/SKILL.md
rmdir /Users/zhangyi/ohmyfeed/.claude/skills/feed/ 2>/dev/null || true
```

- [ ] **Step 3: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add .claude/skills/feed.md
git rm .claude/skills/feed/SKILL.md
git commit -m "refactor: rewrite /feed as orchestrator, split into /fetch + /kb"
```

---

### Task 13: Update README and Final Verification

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update README.md**

Replace the content of `README.md` to reflect the new two-layer architecture:

```markdown
# ohmyfeed

Personal intelligent feed aggregation powered by Claude Code.

给任何 URL，自动抓取、AI 总结、生成每日信息摘要。集成 follow-builders AI builder 追踪和 Obsidian Web Clipper 手动裁剪。

## Quick Start

1. Install dependencies:
   ```bash
   uv sync
   uv run playwright install chromium
   ```

2. Initialize submodules (for follow-builders):
   ```bash
   git submodule update --init
   cd vendor/follow-builders/scripts && npm install
   ```

3. Configure your sources in `feeds.yaml`

4. Set up your profile in `profiles/`

5. Run:
   ```bash
   # Via Claude Code skill (full pipeline)
   /feed

   # Or step by step:
   /fetch           # collect from all sources
   /kb compile      # compile into knowledge base
   /kb digest       # generate daily digest
   ```

## Architecture

```
Layer 1: Fetch (/fetch)          Layer 2: KB (/kb)
┌─────────────────────┐         ┌─────────────────────┐
│ fetchers/browser.py  │         │ kb/compiler.py       │
│ fetchers/rss.py      │→ raw/ →│ kb/ingest.py         │→ kb/ + daily/
│ fetchers/arxiv.py    │   ↑    │                      │
│ fetchers/follow_builders.py│   └─────────────────────┘
└─────────────────────┘   │
                          │
               Web Clipper → raw/clipped/

/feed = /fetch → /kb compile → /kb digest
```

## Project Structure

- `feeds.yaml` — Your information sources (URL + note)
- `profiles/` — Your user profile (Markdown files)
- `prompts/` — Claude analysis prompt templates
- `raw/` — Raw fetched content (auto + manual clip)
- `kb/` — Obsidian-compatible knowledge base (LLM-maintained)
- `daily/` — Generated daily digests
- `vendor/follow-builders/` — AI builder feed (git submodule)
- `src/ohmyfeed/` — Python engine
  - `fetchers/` — Source-specific fetchers
  - `kb/` — Knowledge base compiler and ingest

## Data Sources

- **Any URL** — add to `feeds.yaml`, fetched via Playwright/RSS
- **arxiv** — papers.cool listings + arxiv API
- **follow-builders** — 25 AI builders on X, 6 podcasts, 2 blogs
- **Web Clipper** — manual clips saved to `raw/clipped/`

## Automation

```bash
# Add to system cron for daily auto-digest
30 8 * * * cd /path/to/ohmyfeed && claude -r "run /feed"
```
```

- [ ] **Step 2: Run full test suite**

Run: `cd /Users/zhangyi/ohmyfeed && uv run pytest tests/ -v`
Expected: ALL PASS

- [ ] **Step 3: Verify CLI works end-to-end**

```bash
cd /Users/zhangyi/ohmyfeed
uv run ohmyfeed fetch --help
uv run ohmyfeed kb --help
uv run ohmyfeed kb rebuild-index
```

- [ ] **Step 4: Commit**

```bash
cd /Users/zhangyi/ohmyfeed
git add README.md
git commit -m "docs: update README for two-layer architecture"
```
