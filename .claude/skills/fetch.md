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
