# kb/ Architecture Design

> **For agentic workers:** Use this spec to understand the knowledge base file organization, indexing strategy, and interaction patterns.

**Goal:** Redesign kb/ as a scalable, grep-friendly knowledge base with clear human/agent ownership boundaries, multi-level indexing, topic-based physical organization, and real-time conversation capture.

**Guiding Philosophy:** Karpathy's LLM Knowledge Base — raw data collected → LLM compiles a .md wiki → operated on via CLI for Q&A → incrementally enhanced. The LLM writes and maintains all wiki data; the human rarely touches it directly. Explorations and queries always "add up" in the knowledge base.

---

## 1. Top-Level Directory Structure

```
kb/
├── _index.md                        # Landing page: navigation to wiki, notes, daily
│
├── wiki/                            # Agent's domain — auto-compiled, auto-maintained
│   ├── _index.md                    # Global lookup table (grep-friendly, one row per item)
│   ├── items/                       # All knowledge items
│   │   ├── papers/                  # Academic papers
│   │   │   ├── _index.md            # All papers listed, grouped by topic
│   │   │   ├── ai-safety/           # primary_topic subdirectory
│   │   │   ├── agents/
│   │   │   ├── llm/
│   │   │   └── ...
│   │   ├── articles/                # Blog posts, podcast summaries, deep analyses
│   │   │   ├── _index.md
│   │   │   ├── agents/
│   │   │   ├── startups/
│   │   │   └── ...
│   │   └── news/                    # News events, incidents, announcements
│   │       ├── _index.md
│   │       ├── security/
│   │       ├── open-source/
│   │       └── ...
│   ├── topics/                      # Cross-kind aggregation views
│   │   ├── ai-safety.md
│   │   ├── agents.md
│   │   ├── llm.md
│   │   ├── startups.md
│   │   └── ...
│   └── sources/                     # Information source tracking
│       ├── arxiv.md
│       ├── hackernews.md
│       └── follow-builders.md
│
├── notes/                           # Human's domain — personal writing, ideas
│   ├── ideas/
│   │   ├── _index.md                # Idea index (Open / Archived sections)
│   │   └── <idea-slug>.md           # Expanded idea detail pages
│   ├── journal/                     # Personal journal entries (optional, created on demand)
│   └── reading-notes/               # Manual reading notes (optional)
│
└── daily/                           # Daily digests (Agent-generated)
    ├── 2026-04-04.md
    └── ...
```

### Ownership Rules

| Area | Agent writes | Human writes | Shared |
|------|-------------|-------------|--------|
| `wiki/` | ✅ Full ownership | ❌ Via conversation only | — |
| `wiki/items/*/...` `## User Commentary` | ✅ Appends on user request | ❌ | — |
| `notes/` | ❌ (except ideas append) | ✅ Full ownership | — |
| `notes/ideas/_index.md` | ✅ Appends new ideas | ✅ Edits, archives | ✅ |
| `daily/` | ✅ Generates digests | ❌ | — |
| `_index.md` (top-level) | ✅ Auto-maintains | ❌ | — |

---

## 2. Item Frontmatter Contract

Every file under `wiki/items/` must have this frontmatter:

```yaml
---
title: "Quantifying Self-Preservation Bias in LLMs"
date: 2026-04-04
kind: paper                              # paper | article | news
source: arxiv                            # matches wiki/sources/ slug
url: "https://arxiv.org/abs/2604.02174"
primary_topic: ai-safety                 # determines physical directory path
topics: ["[[ai-safety]]", "[[agents]]"]  # all related topics (wikilink format)
tags: [llm, safety, alignment, self-preservation]  # flat keywords for grep
raw: "[[raw/2026-04-04/arxiv.org-abs-2604.02174]]" # link back to raw data
---
```

### Field Semantics

- **`primary_topic`**: Determines the physical subdirectory. One item, one directory. Chosen as the most specific/dominant topic.
- **`topics`**: Logical membership. An item can belong to multiple topics. Used by topic aggregation pages for cross-kind views.
- **`tags`**: Flat keywords optimized for grep. No wikilinks, no hierarchy. `grep -r "tags:.*alignment" wiki/items/` finds all relevant items.
- **`raw`**: Wikilink to the original raw/ file. Maintains full traceability from compiled wiki back to source data.

### File Naming Convention

Files use **short title slugs** (3-5 keywords from the title, lowercase, hyphenated):

```
self-preservation-bias-llm.md        (not arxiv-2604.02174.md)
mintlify-vfs-rag.md                  (not hn-mintlify-vfs-rag-2026.md)
axios-supply-chain-attack.md         (not hn-axios-supply-chain-2026.md)
proceedrl-process-critic.md          (not arxiv-2604.02006.md)
```

Benefits: human-readable in Obsidian sidebar, meaningful in `ls` output, searchable via glob patterns.

---

## 3. Three-Level Index System

### Level 1: `kb/_index.md` — Landing Page

```markdown
---
updated: 2026-04-04
total_items: 12
total_topics: 5
---

# ohmyfeed Knowledge Base

## Wiki
- [[wiki/_index|📚 All Items Index]]
- Topics: [[ai-safety]] · [[agents]] · [[llm]] · [[startups]] · [[open-source]]
- Sources: [[arxiv]] · [[hackernews]] · [[follow-builders]]

## Notes
- [[notes/ideas/_index|💡 Ideas]]

## Daily
- [[daily/2026-04-04|Latest Digest]]
```

Purpose: Human landing page in Obsidian. Agent's starting point for global navigation.

### Level 2: `wiki/_index.md` — Grep-Friendly Global Lookup Table

```markdown
---
updated: 2026-04-04
item_count: 12
---

# Wiki Index

> Auto-maintained. One row per item for fast grep.

| slug | title | date | kind | primary_topic | tags |
|------|-------|------|------|---------------|------|
| self-preservation-bias-llm | Quantifying Self-Preservation Bias | 2026-04-04 | paper | ai-safety | llm,safety,alignment |
| proceedrl-process-critic | ProCeedRL | 2026-04-04 | paper | agents | llm,agent,rl |
| mintlify-vfs-rag | Mintlify VFS vs RAG | 2026-04-04 | article | agents | llm,rag,agent |
| axios-supply-chain-attack | axios 供应链攻击 | 2026-04-04 | news | security | npm,supply-chain |
```

Purpose: Agent uses `grep "agents" wiki/_index.md` to locate items in one step. The table format ensures each item is one line — perfect for grep.

### Level 3: Kind `_index.md` + Topic Aggregation Pages

**`wiki/items/papers/_index.md`:**
```markdown
# Papers

## ai-safety
- [[self-preservation-bias-llm|Self-Preservation Bias in LLMs]] (2026-04-04)
- [[atbench-long-horizon-safety|ATBench]] (2026-04-04)

## agents
- [[proceedrl-process-critic|ProCeedRL]] (2026-04-04)
- [[memory-forgetting-agents|Memory Forgetting]] (2026-04-04)

## llm
- [[sensemath-number-sense|SenseMath]] (2026-04-04)
```

**`wiki/topics/ai-safety.md`:**
```markdown
---
topic: AI Safety
item_count: 4
updated: 2026-04-04
---

# AI Safety

LLM 安全、对齐、自保偏见、长期 Agent 安全

## Papers
- [[self-preservation-bias-llm|Self-Preservation Bias]] — 能力越强自保偏见越明显
- [[atbench-long-horizon-safety|ATBench]] — 长链任务安全性下降 20-40%

## News
- [[openclaw-cve-2026-33579|OpenClaw CVE]] — 插件沙箱权限提升

## Related Topics
- [[agents]] — Agent 安全是子领域
- [[llm]] — LLM 能力与安全的张力
```

Topic pages are the most valuable entry point for human browsing — they aggregate across kind boundaries.

---

## 4. Agent Retrieval Patterns

```
Scenario A: "AI safety 最近有什么新论文？"
  → grep "ai-safety" wiki/_index.md
  → get slug list
  → read wiki/topics/ai-safety.md for full context

Scenario B: "那篇 self-preservation 论文说了什么？"
  → grep "self-preservation" wiki/_index.md
  → locate slug: self-preservation-bias-llm
  → read wiki/items/papers/ai-safety/self-preservation-bias-llm.md

Scenario C: "上周有什么值得关注的？"
  → read kb/daily/2026-04-04.md (digest has aggregation)
  → follow wikilinks for details

Scenario D: Fuzzy keyword search
  → grep -r "keyword" wiki/items/
  → find matches in body text
```

The three-level index means Agent reaches any item in ≤2 reads (index → topic/kind index → item). Grep on wiki/_index.md provides a fast one-step shortcut.

---

## 5. Conversation Interaction — Real-Time Write-Back

### Trigger Conditions

| Conversation Signal | Write Action |
|---|---|
| User expresses a new idea/insight | Append to `notes/ideas/_index.md` |
| User corrects or comments on an item | Append `## User Commentary` to the item file |
| User discovers cross-item connections | Update `## Related` sections + topic pages |
| User deep-dives and produces new understanding | Update item body + append idea if applicable |
| User says "记一下" / "这个很重要" | Immediately append to ideas |

### User Commentary Format

Appended to wiki/ item files. Agent never overwrites existing commentary — only appends with timestamps:

```markdown
## User Commentary
> 2026-04-04: VFS 的思路可以直接用在 kb/ 的检索上——
> wiki/_index.md 就相当于 Mintlify 的 __path_tree__。

> 2026-04-05: 重新看了一遍，发现 lazy loading 部分
> 对我们的 kb 规模暂时不需要。
```

### Ideas Workflow

**`notes/ideas/_index.md` format:**

```markdown
---
updated: 2026-04-04
---

# Ideas

## Open

- 2026-04-04 — Agent 自动生成 Marp 幻灯片 → [[agent-marp-slides]]
  灵感: [[mintlify-vfs-rag]]  Tags: #output #visualization
- 2026-04-04 — 用 VFS 思路优化 kb 检索
  灵感: [[mintlify-vfs-rag]]  Tags: #architecture #kb
- 2026-04-04 — 每周自动 lint kb 健康度
  Tags: #maintenance

## Archived

- (Human moves completed/abandoned ideas here)
```

**Agent append rules:**
1. New ideas go at the end of `## Open`
2. Fixed format: `- YYYY-MM-DD — <one-line title>`; optional next line for origin + tags
3. If an idea deserves expansion → create `notes/ideas/<slug>.md` and link from index
4. Agent never deletes or moves human's existing ideas

**Expanded idea file (`notes/ideas/<slug>.md`):**

```yaml
---
title: "用 VFS 思路优化 kb 检索"
created: 2026-04-04
status: open
origin: "对话中讨论 Mintlify 文章时产生"
related: ["[[mintlify-vfs-rag]]"]
---
```

---

## 6. Skill Updates Required

### `/kb compile` Changes

- Write items to `wiki/items/<kind>/<primary_topic>/<slug>.md` (new path structure)
- Generate short title slugs from item titles
- Update all three index levels after compilation
- Move daily output to `kb/daily/`

### `/kb` New Sub-Commands

- **`/kb idea <content>`** — Quick-append idea to `notes/ideas/_index.md`
- **`/kb comment <slug> <content>`** — Append User Commentary to specified item
- **`/kb lint`** additions: check stale open ideas, verify commentary consistency, validate index completeness

### `/summary` Changes

- When generating summaries during conversation, write directly to wiki/ (not just raw/)
- Automatically append ideas discovered during discussion

### Index Maintenance

All `_index.md` files are rebuilt by `uv run ohmyfeed kb rebuild-index`. The rebuild must now:
1. Scan `wiki/items/` recursively (new nested structure)
2. Generate the markdown table in `wiki/_index.md`
3. Update each `wiki/items/<kind>/_index.md` grouped by primary_topic
4. Update each `wiki/topics/<topic>.md` with cross-kind item lists
5. Update `kb/_index.md` top-level navigation with current stats

---

## 7. Migration from Current Structure

Current → New mapping:

```
kb/_index.md           → kb/_index.md (rewritten)
kb/items/papers/       → kb/wiki/items/papers/<topic>/ (items redistributed by primary_topic)
kb/items/articles/     → kb/wiki/items/articles/<topic>/
kb/items/news/         → kb/wiki/items/news/<topic>/
kb/topics/             → kb/wiki/topics/
kb/sources/            → kb/wiki/sources/
daily/                 → kb/daily/ (moved into kb/)
(new)                  → kb/notes/ideas/_index.md
(new)                  → kb/wiki/_index.md (global lookup table)
```

File renames: all items get new short-title slugs. Old wikilinks in daily/ and topic pages need updating.

---

## 8. Scalability Considerations

**At ~100 items (current):** Single-level topic subdirectories work fine.

**At ~500 items:** May need sub-topics (e.g., `papers/ai-safety/alignment/`, `papers/ai-safety/interpretability/`). The primary_topic field in frontmatter can use slash notation (`ai-safety/alignment`) to drive deeper nesting.

**At ~1000+ items:** Consider:
- Weekly/monthly summary pages in `kb/daily/` to reduce index scanning
- Topic `_index.md` files split into "recent" (last 30 days) and "archive" sections
- `wiki/_index.md` table paginated or split by kind

The architecture supports incremental deepening without restructuring — just add subdirectory levels as topics grow.
