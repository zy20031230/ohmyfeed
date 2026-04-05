# AutoWiki

LLM-driven personal knowledge base — auto-compile your feeds into an Obsidian wiki.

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
- `src/autowiki/` — Python engine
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
30 8 * * * cd /path/to/autowiki && claude -r "run /feed"
```
