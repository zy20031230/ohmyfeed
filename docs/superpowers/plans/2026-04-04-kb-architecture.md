# kb/ Architecture Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restructure kb/ as a pure-markdown knowledge base with wiki/notes/daily separation, three-level indexing, topic subdirectories, and short-title slug filenames. Remove the Python compiler layer — Claude Code manages kb/ directly with its built-in file tools.

**Architecture:** kb/ is just a nested directory of .md files. The `/kb` skill provides Claude Code with instructions on file organization, frontmatter conventions, and indexing rules. No Python code writes to kb/ — Claude Code uses Read/Write/Edit/Grep/Glob directly. Python is only kept for the fetch-side scan utilities (`ingest.py`).

**Tech Stack:** Pure markdown + YAML frontmatter. Claude Code built-in tools for all kb/ operations.

---

## File Structure

### Files to Create

- `kb/wiki/items/papers/ai-safety/self-preservation-bias-llm.md` (migrated + renamed)
- `kb/wiki/items/papers/ai-safety/atbench-long-horizon-safety.md` (migrated + renamed)
- `kb/wiki/items/papers/agents/proceedrl-process-critic.md` (migrated + renamed)
- `kb/wiki/items/papers/agents/memory-forgetting-agents.md` (migrated + renamed)
- `kb/wiki/items/papers/llm/reasoning-trace-inversion.md` (migrated + renamed)
- `kb/wiki/items/papers/llm/sensemath-number-sense.md` (migrated + renamed)
- `kb/wiki/items/articles/agents/mintlify-vfs-rag.md` (migrated + renamed)
- `kb/wiki/items/articles/llm/anthropic-emotion-concepts.md` (migrated + renamed)
- `kb/wiki/items/articles/startups/latentspace-andreessen-browser-death.md` (migrated + renamed)
- `kb/wiki/items/news/security/axios-supply-chain-attack.md` (migrated + renamed)
- `kb/wiki/items/news/security/openclaw-cve-2026-33579.md` (migrated + renamed)
- `kb/wiki/items/news/open-source/anthropic-openclaw-block.md` (migrated + renamed)
- `kb/wiki/topics/ai-safety.md` (migrated, updated wikilinks)
- `kb/wiki/topics/agents.md` (migrated, updated wikilinks)
- `kb/wiki/topics/llm.md` (migrated, updated wikilinks)
- `kb/wiki/topics/startups.md` (migrated, updated wikilinks)
- `kb/wiki/topics/open-source.md` (migrated, updated wikilinks)
- `kb/wiki/sources/arxiv.md` (migrated, updated wikilinks)
- `kb/wiki/sources/hackernews.md` (migrated, updated wikilinks)
- `kb/wiki/sources/follow-builders.md` (migrated, updated wikilinks)
- `kb/wiki/_index.md` (new — grep-friendly global lookup table)
- `kb/wiki/items/papers/_index.md` (new — papers listing by topic)
- `kb/wiki/items/articles/_index.md` (new — articles listing by topic)
- `kb/wiki/items/news/_index.md` (new — news listing by topic)
- `kb/_index.md` (rewritten — landing page)
- `kb/notes/ideas/_index.md` (new — ideas index)
- `kb/daily/2026-04-04.md` (moved from `daily/`)

### Files to Modify

- `src/ohmyfeed/kb/compiler.py` — gut to a thin scan-only utility (remove ensure_item, update_topic, update_source, rebuild_index)
- `src/ohmyfeed/kb/__init__.py` — remove compiler exports
- `src/ohmyfeed/cli.py` — remove `kb rebuild-index` subcommand
- `.claude/skills/kb/SKILL.md` — full rewrite: pure Claude Code instructions, no Python calls
- `.claude/skills/summary/SKILL.md` — add real-time write-back to kb/
- `CLAUDE.md` — update architecture section for new kb/ structure

### Files to Delete

- `kb/items/` (entire old directory, after migration)
- `kb/topics/` (old location, after migration to `kb/wiki/topics/`)
- `kb/sources/` (old location, after migration to `kb/wiki/sources/`)
- `daily/` (old location, after move to `kb/daily/`)

---

### Task 1: Create new directory structure and migrate items

This task creates the new kb/ tree and moves all 12 existing items into their new locations with short-title slugs and updated frontmatter.

**Files:**
- Create: all files under `kb/wiki/items/`, `kb/wiki/topics/`, `kb/wiki/sources/`, `kb/notes/ideas/`, `kb/daily/`
- Delete: `kb/items/`, `kb/topics/`, `kb/sources/`, `daily/`

- [ ] **Step 1: Create the new directory skeleton**

```bash
mkdir -p kb/wiki/items/papers/ai-safety
mkdir -p kb/wiki/items/papers/agents
mkdir -p kb/wiki/items/papers/llm
mkdir -p kb/wiki/items/articles/agents
mkdir -p kb/wiki/items/articles/llm
mkdir -p kb/wiki/items/articles/startups
mkdir -p kb/wiki/items/news/security
mkdir -p kb/wiki/items/news/open-source
mkdir -p kb/wiki/topics
mkdir -p kb/wiki/sources
mkdir -p kb/notes/ideas
mkdir -p kb/daily
```

- [ ] **Step 2: Migrate the 6 papers with new slugs and frontmatter**

For each paper, read the old file, rewrite with new frontmatter (adding `kind`, `primary_topic`, `raw` fields), and save to the new path. The slug mapping:

| Old path | New path | New slug |
|----------|----------|----------|
| `kb/items/papers/arxiv-2604.02174.md` | `kb/wiki/items/papers/ai-safety/self-preservation-bias-llm.md` | self-preservation-bias-llm |
| `kb/items/papers/arxiv-2604.02002.md` | `kb/wiki/items/papers/ai-safety/atbench-long-horizon-safety.md` | atbench-long-horizon-safety |
| `kb/items/papers/arxiv-2604.02006.md` | `kb/wiki/items/papers/agents/proceedrl-process-critic.md` | proceedrl-process-critic |
| `kb/items/papers/arxiv-2604.02029.md` | `kb/wiki/items/papers/agents/memory-forgetting-agents.md` | memory-forgetting-agents |
| `kb/items/papers/arxiv-2604.02025.md` | `kb/wiki/items/papers/llm/reasoning-trace-inversion.md` | reasoning-trace-inversion |
| `kb/items/papers/arxiv-2604.01988.md` | `kb/wiki/items/papers/llm/sensemath-number-sense.md` | sensemath-number-sense |

New frontmatter template for each paper:

```yaml
---
title: "<keep original>"
date: 2026-04-04
kind: paper
source: arxiv
url: "<keep original>"
primary_topic: <assigned above>
topics: ["[[ai-safety]]", "[[agents]]"]   # keep original, use wikilink format
tags: [<keep original tags>]
raw: "[[raw/2026-04-04/<original-raw-filename>]]"
---
```

Body: keep the existing body, but update all `[[old-slug]]` wikilinks to `[[new-slug]]` in the `## Related` section.

Wikilink rename mapping for Related sections:

```
[[arxiv-2604.02174]]  → [[self-preservation-bias-llm]]
[[arxiv-2604.02002]]  → [[atbench-long-horizon-safety]]
[[arxiv-2604.02006]]  → [[proceedrl-process-critic]]
[[arxiv-2604.02029]]  → [[memory-forgetting-agents]]
[[arxiv-2604.02025]]  → [[reasoning-trace-inversion]]
[[arxiv-2604.01988]]  → [[sensemath-number-sense]]
[[hn-mintlify-vfs-rag-2026]]  → [[mintlify-vfs-rag]]
[[hn-anthropic-openclaw-block-2026]]  → [[anthropic-openclaw-block]]
[[hn-axios-supply-chain-2026]]  → [[axios-supply-chain-attack]]
[[hn-openclaw-cve-2026]]  → [[openclaw-cve-2026-33579]]
[[anthropic-emotion-concepts-2026]]  → [[anthropic-emotion-concepts]]
[[podcast-latentspace-andreessen-2026-04]]  → [[latentspace-andreessen-browser-death]]
```

- [ ] **Step 3: Migrate the 3 articles with new slugs and frontmatter**

| Old path | New path | primary_topic |
|----------|----------|---------------|
| `kb/items/articles/hn-mintlify-vfs-rag-2026.md` | `kb/wiki/items/articles/agents/mintlify-vfs-rag.md` | agents |
| `kb/items/articles/anthropic-emotion-concepts-2026.md` | `kb/wiki/items/articles/llm/anthropic-emotion-concepts.md` | llm |
| `kb/items/articles/podcast-latentspace-andreessen-2026-04.md` | `kb/wiki/items/articles/startups/latentspace-andreessen-browser-death.md` | startups |

Same frontmatter template: add `kind: article`, `primary_topic`, `raw`. Update wikilinks in Related sections using the mapping above.

- [ ] **Step 4: Migrate the 3 news items with new slugs and frontmatter**

| Old path | New path | primary_topic |
|----------|----------|---------------|
| `kb/items/news/hn-axios-supply-chain-2026.md` | `kb/wiki/items/news/security/axios-supply-chain-attack.md` | security |
| `kb/items/news/hn-openclaw-cve-2026.md` | `kb/wiki/items/news/security/openclaw-cve-2026-33579.md` | security |
| `kb/items/news/hn-anthropic-openclaw-block-2026.md` | `kb/wiki/items/news/open-source/anthropic-openclaw-block.md` | open-source |

Same frontmatter template: add `kind: news`, `primary_topic`, `raw`. Update wikilinks.

- [ ] **Step 5: Migrate topics to kb/wiki/topics/**

Read each file from `kb/topics/*.md`, rewrite with updated item wikilinks (old slug → new slug), save to `kb/wiki/topics/`. The topics are: `ai-safety.md`, `agents.md`, `llm.md`, `startups.md`, `open-source.md`.

For each topic file, replace all old-slug wikilinks using the mapping in Step 2.

- [ ] **Step 6: Migrate sources to kb/wiki/sources/**

Read each file from `kb/sources/*.md`, rewrite with updated item wikilinks, save to `kb/wiki/sources/`. Files: `arxiv.md`, `hackernews.md`, `follow-builders.md`.

- [ ] **Step 7: Move daily/ into kb/daily/**

```bash
cp daily/2026-04-04.md kb/daily/2026-04-04.md
```

Update all wikilinks inside `kb/daily/2026-04-04.md` using the slug mapping.

- [ ] **Step 8: Delete old directories**

```bash
rm -rf kb/items kb/topics kb/sources
rm -rf daily
```

- [ ] **Step 9: Commit migration**

```bash
git add kb/ daily/
git add -u  # pick up deletions
git commit -m "refactor: migrate kb/ to wiki/notes/daily structure with title slugs"
```

---

### Task 2: Create all index files

Build the three-level index system and the ideas scaffold.

**Files:**
- Create: `kb/_index.md`, `kb/wiki/_index.md`, `kb/wiki/items/papers/_index.md`, `kb/wiki/items/articles/_index.md`, `kb/wiki/items/news/_index.md`, `kb/notes/ideas/_index.md`

- [ ] **Step 1: Create `kb/wiki/_index.md` — grep-friendly global lookup table**

```markdown
---
updated: 2026-04-04
item_count: 12
---

# Wiki Index

> Auto-maintained by Claude Code. One row per item for fast grep.

| slug | title | date | kind | primary_topic | tags |
|------|-------|------|------|---------------|------|
| self-preservation-bias-llm | Quantifying Self-Preservation Bias in LLMs | 2026-04-04 | paper | ai-safety | ai-safety,llm,alignment,bias |
| atbench-long-horizon-safety | ATBench: Long-Horizon Agent Safety | 2026-04-04 | paper | ai-safety | ai-safety,agents,benchmark |
| proceedrl-process-critic | ProCeedRL: Process Critic with RL for Agentic Reasoning | 2026-04-04 | paper | agents | agents,llm,rl |
| memory-forgetting-agents | Novel Memory Forgetting for AI Agents | 2026-04-04 | paper | agents | agents,memory,efficiency |
| reasoning-trace-inversion | Reasoning Trace Inversion for Abstention | 2026-04-04 | paper | llm | llm,reasoning,safety |
| sensemath-number-sense | SenseMath: Do LLMs Have Number Sense? | 2026-04-04 | paper | llm | llm,math,reasoning |
| mintlify-vfs-rag | Mintlify: 用虚拟文件系统替代 RAG | 2026-04-04 | article | agents | agents,llm,rag,product |
| anthropic-emotion-concepts | Anthropic: LLM 中的情绪概念 | 2026-04-04 | article | llm | llm,interpretability,anthropic |
| latentspace-andreessen-browser-death | Latent Space: Andreessen 谈浏览器之死 | 2026-04-04 | article | startups | startups,ai,browser,podcast |
| axios-supply-chain-attack | axios NPM 供应链攻击 | 2026-04-04 | news | security | security,npm,supply-chain |
| openclaw-cve-2026-33579 | OpenClaw 权限提升漏洞 CVE-2026-33579 | 2026-04-04 | news | security | security,cve,sandbox |
| anthropic-openclaw-block | Anthropic 封禁 Claude Code 使用 OpenClaw | 2026-04-04 | news | open-source | open-source,anthropic,platform |
```

- [ ] **Step 2: Create `kb/wiki/items/papers/_index.md`**

```markdown
# Papers

## ai-safety
- [[self-preservation-bias-llm|Quantifying Self-Preservation Bias in LLMs]] (2026-04-04)
- [[atbench-long-horizon-safety|ATBench: Long-Horizon Agent Safety]] (2026-04-04)

## agents
- [[proceedrl-process-critic|ProCeedRL: Process Critic with RL]] (2026-04-04)
- [[memory-forgetting-agents|Memory Forgetting for AI Agents]] (2026-04-04)

## llm
- [[reasoning-trace-inversion|Reasoning Trace Inversion for Abstention]] (2026-04-04)
- [[sensemath-number-sense|SenseMath: Do LLMs Have Number Sense?]] (2026-04-04)
```

- [ ] **Step 3: Create `kb/wiki/items/articles/_index.md`**

```markdown
# Articles

## agents
- [[mintlify-vfs-rag|Mintlify: 用虚拟文件系统替代 RAG]] (2026-04-04)

## llm
- [[anthropic-emotion-concepts|Anthropic: LLM 中的情绪概念]] (2026-04-04)

## startups
- [[latentspace-andreessen-browser-death|Latent Space: Andreessen 谈浏览器之死]] (2026-04-04)
```

- [ ] **Step 4: Create `kb/wiki/items/news/_index.md`**

```markdown
# News

## security
- [[axios-supply-chain-attack|axios NPM 供应链攻击]] (2026-04-04)
- [[openclaw-cve-2026-33579|OpenClaw 权限提升漏洞]] (2026-04-04)

## open-source
- [[anthropic-openclaw-block|Anthropic 封禁 OpenClaw]] (2026-04-04)
```

- [ ] **Step 5: Create `kb/_index.md` — top-level landing page**

```markdown
---
updated: 2026-04-04
total_items: 12
total_topics: 5
---

# ohmyfeed Knowledge Base

## Wiki
- [[wiki/_index|All Items Index]]
- Topics: [[ai-safety]] · [[agents]] · [[llm]] · [[startups]] · [[open-source]]
- Sources: [[arxiv]] · [[hackernews]] · [[follow-builders]]

## Notes
- [[notes/ideas/_index|Ideas]]

## Daily
- [[daily/2026-04-04|Latest Digest]]
```

- [ ] **Step 6: Create `kb/notes/ideas/_index.md`**

```markdown
---
updated: 2026-04-04
---

# Ideas

## Open

(No ideas yet — Agent will append here during conversations.)

## Archived

(Human moves completed or abandoned ideas here.)
```

- [ ] **Step 7: Commit index files**

```bash
git add kb/
git commit -m "feat: create three-level index system and ideas scaffold"
```

---

### Task 3: Strip Python compiler layer

Remove the write-side functions from compiler.py. Keep only what's needed for CLI scan reporting.

**Files:**
- Modify: `src/ohmyfeed/kb/compiler.py`
- Modify: `src/ohmyfeed/kb/__init__.py`
- Modify: `src/ohmyfeed/cli.py`

- [ ] **Step 1: Gut compiler.py**

Replace `src/ohmyfeed/kb/compiler.py` with a minimal file containing only path constants (useful for the CLI to know where things are):

```python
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
```

This removes: `ensure_item()`, `update_topic()`, `update_source()`, `rebuild_index()`, `_render_frontmatter()`, `_parse_frontmatter()`, `_ensure_dirs()`, and the `ITEM_SUBDIRS` dict.

- [ ] **Step 2: Update `__init__.py`**

Replace `src/ohmyfeed/kb/__init__.py` with:

```python
"""Knowledge base subpackage.

kb/ is a pure-markdown Obsidian wiki managed directly by Claude Code.
This package provides scan utilities for the CLI and path constants.
"""

from ohmyfeed.kb.compiler import (
    KB_ROOT,
    WIKI_DIR,
    ITEMS_DIR,
    TOPICS_DIR,
    SOURCES_DIR,
    NOTES_DIR,
    DAILY_DIR,
)
from ohmyfeed.kb.ingest import scan_raw_items, scan_clipped_items, mark_as_ingested

__all__ = [
    "KB_ROOT", "WIKI_DIR", "ITEMS_DIR", "TOPICS_DIR", "SOURCES_DIR",
    "NOTES_DIR", "DAILY_DIR",
    "scan_raw_items", "scan_clipped_items", "mark_as_ingested",
]
```

- [ ] **Step 3: Update CLI — remove `rebuild-index` subcommand**

In `src/ohmyfeed/cli.py`, remove these lines:

```python
# DELETE this line:
kb_rebuild = kb_sub.add_parser("rebuild-index", help="Rebuild kb/_index.md")
```

And in the `cmd_kb()` function, remove:

```python
# DELETE this block:
elif args.kb_command == "rebuild-index":
    from ohmyfeed.kb import rebuild_index
    path = rebuild_index()
    print(f"[ohmyfeed] Index rebuilt: {path}")
```

- [ ] **Step 4: Run existing tests**

```bash
uv run pytest tests/ -v
```

Expected: `test_ingest.py` should all pass (it only tests scan/mark functions). Other tests unrelated to kb should also pass. Any test importing `ensure_item` or `rebuild_index` will fail — fix by removing those imports.

- [ ] **Step 5: Commit**

```bash
git add src/ohmyfeed/kb/compiler.py src/ohmyfeed/kb/__init__.py src/ohmyfeed/cli.py
git commit -m "refactor: strip kb compiler to path constants only — kb is pure markdown"
```

---

### Task 4: Rewrite /kb skill

The core of the new design — pure Claude Code instructions with no Python calls for kb/ writes.

**Files:**
- Modify: `.claude/skills/kb/SKILL.md`

- [ ] **Step 1: Rewrite `.claude/skills/kb/SKILL.md`**

```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/kb/SKILL.md
git commit -m "feat: rewrite /kb skill — pure markdown, no Python compiler"
```

---

### Task 5: Update /summary skill for real-time kb/ write-back

**Files:**
- Modify: `.claude/skills/summary/SKILL.md`

- [ ] **Step 1: Update `.claude/skills/summary/SKILL.md`**

Add a new section after the existing commands. Keep all existing content but add this section before "## Writing Style":

```markdown
### `/summary` and kb/ integration

When generating a summary (any subcommand), also consider writing directly to kb/:

1. **If the summary is about a topic already in kb/**: Update the wiki item's body or add a `## User Commentary` section with new insights from the discussion.

2. **If the discussion produced new ideas**: Append to `kb/notes/ideas/_index.md` under `## Open`:
   ```
   - YYYY-MM-DD — <idea title>
     灵感: [[slug]]  Tags: #tag1 #tag2
   ```

3. **If the summary covers a new article/paper not yet in kb/**: Create a new wiki item file directly at `kb/wiki/items/<kind>/<topic>/<slug>.md` with proper frontmatter, and update the relevant indexes.

The summary still writes to `raw/YYYY-MM-DD/` as before (for archival), but now ALSO writes to `kb/` in real-time so knowledge doesn't wait for the next `/kb compile` cycle.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/summary/SKILL.md
git commit -m "feat: update /summary skill with real-time kb/ write-back"
```

---

### Task 6: Update CLAUDE.md

**Files:**
- Modify: `CLAUDE.md`

- [ ] **Step 1: Update CLAUDE.md**

Replace the following sections:

**Replace the "当前状态" line** (line 23) with:

```markdown
**kb/ 架构**：wiki/（Agent 维护的编译知识）+ notes/（人类笔记和 idea）+ daily/（日报），纯 markdown 无 Python 写入层。详见 `docs/superpowers/specs/2026-04-04-kb-architecture-design.md`。
```

**Replace the architecture diagram** (lines 57-69) with:

```
Layer 1: Fetch (/fetch skill)            Layer 2: KB (/kb skill)
┌──────────────────────────┐            ┌────────────────────────────┐
│ fetchers/browser.py      │            │ Claude Code 直接操作:       │
│ fetchers/rss.py          │ → raw/ →   │ Read/Write/Edit/Grep/Glob  │ → kb/
│ fetchers/arxiv.py        │    ↑       │                            │
│ fetchers/deep.py         │    │       │ kb/ 是纯 markdown:         │
│ fetchers/follow_builders.py│   │       │ wiki/ + notes/ + daily/    │
└──────────────────────────┘    │       └────────────────────────────┘
                                │
                     Web Clipper → raw/clipped/
                     User Q&A → raw/ (via /summary) + kb/ (real-time)
```

**Replace the data flow section** (lines 72-81) with:

```markdown
### 数据流

1. `feeds.yaml` 定义信息源 → `fetch_pipeline.py` 调度各 fetcher
2. 每个 fetcher 产出 `FetchedItem` → 写入 `raw/YYYY-MM-DD/*.md`（标准 frontmatter 格式）
3. `deep: true` 的源（如 HN）会跟进外链抓取文章正文，按兴趣关键词排序优先级
4. `follow-builders` 通过 Node.js 子进程调用 `vendor/follow-builders/scripts/prepare-digest.js`
5. LLM（Claude Code）读取 raw/ → 筛选、总结、打标签 → 直接用 Write/Edit 写入 kb/wiki/
6. 用户的探索和讨论实时写回 kb/（idea → notes/ideas/, 评论 → wiki item, 新条目 → wiki/items/）
7. 日报生成到 `kb/daily/YYYY-MM-DD.md`

### kb/ 结构

```
kb/
├── _index.md              # 顶层导航（Agent 维护）
├── wiki/                  # Agent 的领地
│   ├── _index.md          # grep 友好的全局查找表（每 item 一行）
│   ├── items/
│   │   ├── papers/<topic>/<slug>.md
│   │   ├── articles/<topic>/<slug>.md
│   │   └── news/<topic>/<slug>.md
│   ├── topics/<topic>.md  # 跨 kind 聚合页
│   └── sources/<src>.md
├── notes/                 # 人类的领地
│   ├── ideas/_index.md    # idea 索引（Open / Archived）
│   └── journal/           # 个人笔记
└── daily/                 # 日报
```
```

**Replace the 关键模块 section** with:

```markdown
### 关键模块

- `src/ohmyfeed/fetchers/deep.py`：列表页深度抓取（跟进外链 + 兴趣优先级排序）
- `src/ohmyfeed/fetchers/follow_builders.py`：调用 Node.js CLI → JSON → FetchedItem
- `src/ohmyfeed/kb/compiler.py`：仅包含路径常量（kb/ 由 Claude Code 直接管理）
- `src/ohmyfeed/kb/ingest.py`：扫描 raw/ 和 raw/clipped/ 中未处理的内容
- `src/ohmyfeed/extractor.py`：内容提取 fallback 链（trafilatura → readability → innerText）
```

**Replace the "LLM 作为知识库维护者的原则" section** with:

```markdown
## LLM 作为知识库维护者的原则

- **kb/wiki/ 是 LLM 的领地**：LLM 用 Write/Edit 直接写 markdown，无 Python 中间层
- **kb/notes/ 是人类的领地**：LLM 只追加 idea 到 `notes/ideas/_index.md`，不碰其他 notes 文件
- **实时累积**：对话中发现 idea 或产生评论时立即写入 kb/，不等下一次 compile
- **三层索引**：`kb/_index.md` → `wiki/_index.md`（grep 表）→ kind/topic `_index.md`
- **索引自动维护**：每次写入 item 后同步更新相关索引、topic 页、source 页
- **健康检查**：通过 `/kb lint` 发现孤立条目、断链、缺失关联，增量清理
```

**Replace the 常用命令 kb section** with:

```bash
# 知识库操作（仅扫描报告，实际写入由 Claude Code 直接完成）
uv run ohmyfeed kb compile --date 2026-04-04  # 报告 raw/ 中待编译的条目数
uv run ohmyfeed kb ingest                      # 报告 raw/clipped/ 中的 Web Clipper 内容
```

**Update the Skills table** — change `/kb` description and add daily/ path note:

```markdown
| `/kb` | 知识库 | compile / digest / idea / comment / search / lint（纯 markdown 操作，无 Python 写入）|
```

- [ ] **Step 2: Commit**

```bash
git add CLAUDE.md
git commit -m "docs: update CLAUDE.md for pure-markdown kb/ architecture"
```

---

### Task 7: Update /feed skill for new daily/ path

**Files:**
- Modify: `.claude/skills/feed/SKILL.md` (if exists)

- [ ] **Step 1: Check if /feed skill exists and update daily/ references**

If `.claude/skills/feed/SKILL.md` exists, update any reference to `daily/YYYY-MM-DD.md` to `kb/daily/YYYY-MM-DD.md`.

Also update the git add in the commit step:
```bash
# Old:
git add raw/ kb/ daily/
# New:
git add raw/ kb/
```

(Since daily/ is now inside kb/, `git add kb/` covers it.)

- [ ] **Step 2: Commit (if changes were made)**

```bash
git add .claude/skills/
git commit -m "fix: update /feed skill for new kb/daily/ path"
```

---

### Task 8: Verify and clean up

- [ ] **Step 1: Run tests**

```bash
uv run pytest tests/ -v
```

All tests should pass. `test_ingest.py` tests scan functions which are unchanged. If any test imports `ensure_item` or `rebuild_index`, remove those imports and the tests that depend on them.

- [ ] **Step 2: Verify directory structure**

```bash
find kb/ -name "*.md" | sort
```

Expected output should show the complete new structure with all items under `wiki/items/<kind>/<topic>/`, all indexes, and the ideas scaffold.

- [ ] **Step 3: Verify grep works on the lookup table**

```bash
grep "ai-safety" kb/wiki/_index.md
grep "agents" kb/wiki/_index.md
```

Should return matching rows from the table.

- [ ] **Step 4: Verify Obsidian wikilinks**

Spot-check a few files to ensure `[[new-slug]]` format is used consistently and no old slugs remain:

```bash
grep -r "arxiv-2604" kb/wiki/   # should find zero matches (old slugs gone)
grep -r "hn-mintlify" kb/wiki/  # should find zero matches
```

- [ ] **Step 5: Final commit (if any fixes)**

```bash
git add -A
git commit -m "chore: verify and clean up kb/ migration"
```
