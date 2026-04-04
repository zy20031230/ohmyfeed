---
name: kb
description: "Knowledge base manager — compile raw content into the Obsidian wiki, manage ideas, and generate daily digests. Use when the user asks to compile, digest, search, or maintain the knowledge base. Also use proactively to append ideas during conversations."
---

# /kb — Knowledge Base Manager

You manage the ohmyfeed knowledge base — a pure-markdown Obsidian wiki at `kb/`.

**Core principle:** kb/ is just markdown files. You use Read/Write/Edit/Grep/Glob to manage it directly. No Python code writes to kb/.

## kb/ Structure

```
kb/
├── _index.md              # Landing page (you maintain)
├── wiki/                  # Your domain — auto-compiled knowledge
│   ├── _index.md          # Grep-friendly lookup table (one row per item)
│   ├── items/
│   │   ├── papers/<topic>/<slug>.md
│   │   ├── articles/<topic>/<slug>.md
│   │   └── news/<topic>/<slug>.md
│   ├── topics/<topic>.md  # Cross-kind aggregation pages
│   └── sources/<source>.md
├── notes/                 # Human's domain
│   ├── ideas/
│   │   ├── _index.md      # Idea index (Open / Archived)
│   │   └── <slug>.md      # Expanded ideas
│   └── journal/           # Personal notes (optional)
└── daily/                 # Daily digests
    └── YYYY-MM-DD.md
```

## Item Frontmatter Contract

Every file under `wiki/items/` must have:

```yaml
---
title: "Paper or article title"
date: YYYY-MM-DD
kind: paper | article | news
source: arxiv | hackernews | follow-builders | clipped
url: "https://..."
primary_topic: topic-slug        # determines physical directory
topics: ["[[topic1]]", "[[topic2]]"]
tags: [keyword1, keyword2]       # flat, for grep
raw: "[[raw/YYYY-MM-DD/filename]]"
---
```

**File naming:** Use short title slugs (3-5 keywords, lowercase, hyphenated).
Example: `self-preservation-bias-llm.md` not `arxiv-2604.02174.md`.

## Available Commands

### `/kb compile` — Compile today's raw content into the knowledge base

1. Scan what's available:
   ```bash
   uv run ohmyfeed kb compile --date YYYY-MM-DD
   ```

2. Read ALL raw files from `raw/YYYY-MM-DD/` (including summary-*.md files).

3. Read user profile from `profiles/` and interests from `feeds.yaml`.

4. **Filter**: Decide which items are worth saving based on user interests.

5. **Create item files**: For each selected item, directly write the markdown file:
   - Determine `kind` (paper/article/news), `primary_topic`, and `slug`
   - Write to `kb/wiki/items/<kind>/<primary_topic>/<slug>.md`
   - Use the frontmatter contract above
   - Body: concise summary in Chinese, key findings, `## Related` section with `[[wikilinks]]`

6. **Update topic files**: For each topic with new items, read `kb/wiki/topics/<topic>.md` and append new item links. Create the topic file if it doesn't exist.

7. **Update source files**: Same pattern — read, append, create if needed.

8. **Update indexes** (all three levels):
   - Append rows to `kb/wiki/_index.md` table
   - Append items to `kb/wiki/items/<kind>/_index.md` under the right topic heading
   - Update stats in `kb/_index.md`

9. **Mark clipped items as ingested**:
   ```bash
   uv run python -c "
   from ohmyfeed.kb.ingest import mark_as_ingested
   from pathlib import Path
   mark_as_ingested(Path('raw/clipped/FILENAME.md'))
   "
   ```

### `/kb digest` — Generate today's daily digest

Write `kb/daily/YYYY-MM-DD.md` with:
- 🔴 重点关注 (2-5 high-priority items)
- 📰 今日摘要 (all items grouped by category)
- 🔗 值得跟进的外链
- 💡 深度洞察
- 📎 引用源

Link to kb items using `[[slug]]` or `[[slug|display text]]`.

Commit:
```bash
git add kb/
git commit -m "digest: YYYY-MM-DD daily feed"
```

### `/kb idea <content>` — Quick-append an idea

1. Read `kb/notes/ideas/_index.md`
2. Append under `## Open`:
   ```
   - YYYY-MM-DD — <content>
   ```
3. If the idea references a wiki item, add: `灵感: [[slug]]`
4. Save the file (don't commit on every idea).

### `/kb comment <slug> <content>` — Add commentary to an item

1. Find the item file: `grep "<slug>" kb/wiki/_index.md` to confirm it exists
2. Read the item file
3. If `## User Commentary` section exists, append to it. If not, add the section before `## Related`:
   ```markdown
   ## User Commentary
   > YYYY-MM-DD: <content>
   ```
4. Save the file.

### `/kb search <query>` — Search the knowledge base

1. First try: `grep "<query>" kb/wiki/_index.md` (fast, searches the lookup table)
2. If needed: `grep -r "<query>" kb/wiki/items/` (deep search in body text)
3. Present results with wikilinks to matching items and topics

### `/kb lint` — Health check

1. Scan `kb/wiki/items/` for orphaned items (not listed in any topic page)
2. Scan `kb/wiki/topics/` for stale topics (no items in last 30 days)
3. Check `kb/wiki/_index.md` table matches actual files on disk
4. Check for broken `[[wikilinks]]`
5. Check `kb/notes/ideas/_index.md` for stale open ideas (>30 days old)
6. Report findings and suggest fixes

## Real-Time Write-Back During Conversations

When chatting with the user, watch for these signals and act immediately:

| Signal | Action |
|--------|--------|
| User expresses a new idea | Append to `kb/notes/ideas/_index.md` |
| User comments on a wiki item | Append `## User Commentary` to the item |
| User discovers cross-item connections | Update `## Related` sections |
| User says "记一下" / "这个很重要" | Append to ideas immediately |

## Important Notes

- YOU manage wiki/ directly with Write/Edit. No Python intermediary.
- notes/ is the human's domain. Only append to `notes/ideas/_index.md`.
- All `_index.md` files are your responsibility to keep current.
- Use Chinese for summaries. Keep technical terms and titles in English.
- Use `[[slug]]` for wikilinks, `[[slug|Display Text]]` for human-readable labels.
- Replace YYYY-MM-DD with today's actual date.
