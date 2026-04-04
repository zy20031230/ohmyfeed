---
name: fetch
description: "Web information collector — fetch content from all configured sources into raw/. Supports deep fetch mode for listing pages (HN, blog archives) that follows article links. Generates a quick-browse summary after each fetch."
---

# /fetch — Web Information Collector

You are running the ohmyfeed fetch layer. This collects content from all configured sources and saves raw markdown to `raw/YYYY-MM-DD/`.

## Available Commands

### `/fetch` (no args) — Fetch all sources + generate browse summary

#### Phase 1: Fetch

1. Run the fetch pipeline:
   ```bash
   uv run ohmyfeed fetch
   ```

2. Sources with `deep: true` in `feeds.yaml` automatically follow outlinks to fetch article content (e.g. HN stories, blog posts from archive pages).

3. If follow-builders is enabled in `feeds.yaml`, the pipeline automatically calls follow-builders too.

4. Check output:
   ```bash
   ls raw/YYYY-MM-DD/ | wc -l
   ```

#### Phase 2: Generate Quick Browse Summary

After the fetch pipeline completes, generate a summary file for quick browsing.

5. Read ALL the raw markdown files from `raw/YYYY-MM-DD/`:
   ```bash
   ls raw/YYYY-MM-DD/*.md
   ```

6. Read the user interests from `feeds.yaml` and profile from `profiles/`.

7. Generate `raw/YYYY-MM-DD/_browse.md` — a quick overview file structured like this:

   ```markdown
   ---
   title: "Quick Browse — YYYY-MM-DD"
   source_type: summary
   fetched_at: <now>
   ---

   # Quick Browse — YYYY-MM-DD

   > N items fetched from M sources. Here's what caught my eye based on your interests.

   ## Highlights (top 5-8 items worth reading)

   For each highlight:
   - **Title** — 1-2 sentence summary of why it matters
   - Source: [domain] | Link: [[raw-filename]]

   ## By Category

   ### AI / LLM / Agent
   - Item title — one-line summary [[raw-filename]]

   ### Startups / Products
   - ...

   ### Economy
   - ...

   ### Other Notable
   - Items that don't match interests but are unusually popular or interesting

   ## Deep Fetch Results
   (For sources with deep: true)
   - HN: fetched N articles, M had substantial content
   - List which articles were fetched with one-line summaries

   ## Suggested Deep Dives
   - 2-3 items worth discussing further, with brief reasons why
   ```

8. The `_browse.md` file uses `[[filename]]` links to other raw files so the user can click through in Obsidian.

9. Print a terminal summary showing the highlights.

Replace YYYY-MM-DD with today's actual date.

### `/fetch add <URL>` — Add a new source

1. Read `feeds.yaml`
2. Add the new source with the URL. Ask the user for a brief note.
3. Ask if this is a listing page that should use deep fetch mode.
4. Write updated `feeds.yaml`
5. Commit the change

### `/fetch sources` — List current sources

1. Read `feeds.yaml` and print all sources with their notes
2. Show which sources have `deep: true` enabled
3. Show whether follow-builders is enabled

### `/fetch explore` — Discover new sources

1. Read `profiles/` and `feeds.yaml`
2. Read `prompts/discover.md`
3. Based on user interests, suggest 3-5 new sources
4. If user approves any, add them to `feeds.yaml`

## Deep Fetch Mode

Sources with `deep: true` in feeds.yaml get special treatment:
- The pipeline fetches the listing page first (titles + links)
- Then follows up to `deep_max` (default 10) outlinks to grab article content
- Each article becomes a separate raw markdown file
- Good for: HN, blog archives, subreddits, newsletter indexes

Example config:
```yaml
- url: https://news.ycombinator.com
  note: "只关注 AI、创业相关的帖子"
  deep: true
  deep_max: 10
```

## Important Notes

- Always use `uv run` to execute Python commands
- The fetch step uses Playwright headless browser for web/social sources
- Arxiv papers are fetched via papers.cool listing + arxiv API
- follow-builders uses Node.js — requires `vendor/follow-builders/` submodule
- Replace YYYY-MM-DD with today's actual date
- This skill writes to `raw/` only. It does NOT touch `kb/` or `daily/`.
- The `_browse.md` summary is the bridge between fetch and your reading — use it to decide what to explore further with `/summary`.
