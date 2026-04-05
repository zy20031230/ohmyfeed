<h1 align="center">AutoWiki</h1>

<p align="center">
  <strong>Your LLM Compiles a Knowledge Base. You Just Read It.</strong><br>
  <sub>Implementing <a href="https://x.com/karpathy/status/1911101737498091651">Karpathy's LLM Knowledge Base</a> vision — raw feeds in, Obsidian wiki out.</sub>
</p>

<p align="center">
  <a href="#-quick-start"><img src="https://img.shields.io/badge/Quick_Start-5_min-blue?style=for-the-badge" alt="Quick Start"></a>
  <a href="#-how-it-works"><img src="https://img.shields.io/badge/How_It_Works-Architecture-green?style=for-the-badge" alt="Architecture"></a>
  <a href="#-the-karpathy-pattern"><img src="https://img.shields.io/badge/Karpathy-LLM_Wiki-ff69b4?style=for-the-badge" alt="Karpathy Pattern"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-≥3.12-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/LLM-Claude_Code-blueviolet?logo=anthropic&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/IDE-Obsidian-7c3aed?logo=obsidian&logoColor=white" alt="Obsidian">
  <img src="https://img.shields.io/badge/format-Markdown_+_Wikilinks-orange" alt="Markdown">
  <img src="https://img.shields.io/badge/output-Daily_Digest-brightgreen" alt="Daily Digest">
</p>

---

## The Problem

You subscribe to dozens of information sources — arXiv papers, Hacker News, blogs, podcasts, X threads. Every day, hundreds of items flow past you. You skim, forget, and repeat. **Your reading never compounds.**

## The Solution

AutoWiki is an **LLM-powered personal knowledge base** that turns your daily information intake into a living, interconnected wiki:

1. **Fetch** — Automatically collect from all your sources (RSS, web pages, arXiv, social feeds)
2. **Compile** — An LLM reads the raw data, summarizes it, tags it, and links it into a structured wiki
3. **Accumulate** — Your explorations, questions, and ideas feed back into the wiki, making it smarter over time

**You browse it in Obsidian. The LLM writes and maintains everything. Your knowledge compounds.**

---

## What Makes AutoWiki Different

<table>
<tr>
<td width="50%">

### 🧠 The LLM Is the Librarian

Unlike traditional RSS readers or note-taking apps, the LLM doesn't just *display* your feeds — it **compiles** them into a wiki. Summaries, backlinks, topic pages, cross-references, trend analysis — all maintained automatically. You never manually organize anything.

</td>
<td width="50%">

### 🏠 Two Domains, Clear Boundaries

The knowledge base has two distinct zones: **`wiki/`** is the agent's domain (auto-compiled, auto-maintained), and **`notes/`** is your domain (ideas, journal, reading notes). The agent never overwrites your notes. You never need to maintain the wiki.

</td>
</tr>
<tr>
<td width="50%">

### 💡 Proactive Idea Capture

During any conversation, when you express an insight or make a connection, the agent **immediately** captures it into your ideas index. It doesn't wait for you to "save" — it proactively organizes your thinking into the human notes space, building a growing backlog of ideas linked to their source material.

</td>
<td width="50%">

### 📈 Knowledge That Compounds

Every question you ask, every article you explore, every comment you make — it all writes back into the wiki. The more you use it, the richer it gets. This is what Karpathy describes: *"my own explorations and queries always add up in the knowledge base."*

</td>
</tr>
</table>

---

## 💎 The Karpathy Pattern

AutoWiki is a full implementation of [Andrej Karpathy's LLM Knowledge Base](https://x.com/karpathy/status/1911101737498091651) concept:

> *"Using LLMs to build personal knowledge bases... a large fraction of my recent token throughput is going less into manipulating code, and more into manipulating knowledge (stored as markdown and images)."*

| Karpathy's Vision | AutoWiki's Implementation |
|---|---|
| *"Index source documents into a raw/ directory"* | `raw/` — auto-fetched from feeds + manual clips via Obsidian Web Clipper |
| *"LLM incrementally compiles a wiki (.md files)"* | `kb/wiki/` — LLM writes summaries, tags, backlinks, topic pages |
| *"Backlinks, categorizes into concepts, writes articles, links them"* | Three-level index system + `[[wikilinks]]` + topic aggregation pages |
| *"Use Obsidian as the IDE frontend"* | Entire project root is an Obsidian vault |
| *"LLM writes and maintains all the data, I rarely touch it"* | Agent owns `wiki/`, human owns `notes/` — clear separation |
| *"Ask complex questions against the wiki"* | Agent reads indexes + grep to answer questions at scale |
| *"Explorations and queries always add up"* | Real-time write-back: ideas, comments, and new connections accumulate |
| *"LLM health checks over the wiki"* | `/kb lint` — finds broken links, stale data, missing connections |

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.12+** with [uv](https://github.com/astral-sh/uv)
- **Claude Code** (the LLM agent that maintains the wiki)
- **Obsidian** (your reading interface)

### Setup

```bash
# 1. Clone and install
git clone https://github.com/user/autowiki.git
cd autowiki
uv sync
uv run playwright install chromium

# 2. (Optional) Initialize follow-builders submodule
git submodule update --init
cd vendor/follow-builders/scripts && npm install && cd ../../..

# 3. Configure your sources
# Edit feeds.yaml — add URLs you want to follow

# 4. Open in Obsidian
# Point Obsidian at the project root as a vault
```

### Daily Workflow

```bash
# Full pipeline: fetch → compile → digest
/feed

# Or step by step:
/fetch              # Collect from all sources → raw/
/kb compile         # LLM compiles raw/ into wiki/
/kb digest          # Generate daily digest

# Explore and interact:
/kb search <query>  # Search the knowledge base
/kb idea <thought>  # Capture an idea
/kb lint            # Health check the wiki
```

### Automation

```bash
# Add to cron for daily auto-digest
30 8 * * * cd /path/to/autowiki && claude -r "run /feed"
```

---

## 🏗 How It Works

```
                    ┌─────────────────────────────────────────────────────┐
                    │                   Obsidian Vault                     │
                    │                  (Your Reading UI)                   │
                    └───────────┬──────────────┬──────────────┬───────────┘
                                │              │              │
                    ┌───────────▼──┐  ┌────────▼────────┐  ┌─▼──────────┐
                    │  kb/wiki/    │  │  kb/notes/      │  │ kb/daily/  │
                    │  Agent's     │  │  Human's        │  │ Digests    │
                    │  Domain      │  │  Domain         │  │            │
                    └───────────▲──┘  └────────▲────────┘  └────────────┘
                                │              │
                    ┌───────────┴──────────────┴──────────────────────────┐
                    │              LLM (Claude Code)                       │
                    │   Reads raw/ → Summarizes → Tags → Links → Writes   │
                    │   Captures ideas → Answers questions → Lints wiki   │
                    └───────────────────────▲─────────────────────────────┘
                                            │
                    ┌───────────────────────┴─────────────────────────────┐
                    │                     raw/                             │
                    │   Auto-fetched content + Web Clipper manual clips    │
                    └───────────────────────▲─────────────────────────────┘
                                            │
              ┌──────────┬──────────┬───────┴───┬──────────┬──────────────┐
              │          │          │           │          │              │
          ┌───▼──┐  ┌───▼──┐  ┌───▼───┐  ┌───▼───┐  ┌──▼───┐  ┌──────▼──────┐
          │  HN  │  │ arXiv│  │  RSS  │  │ Blogs │  │Social│  │ Web Clipper │
          │(deep)│  │papers│  │ feeds │  │      │  │feeds │  │  (manual)   │
          └──────┘  └──────┘  └───────┘  └───────┘  └──────┘  └─────────────┘
```

### Two Decoupled Layers

| Layer | What It Does | How |
|-------|-------------|-----|
| **Fetch** (`/fetch`) | Collects content from configured sources | Python fetchers (Playwright, RSS, arXiv API) → `raw/*.md` |
| **Knowledge Base** (`/kb`) | Compiles raw data into a structured wiki | LLM reads `raw/` → writes `kb/` directly via Claude Code tools |

The two layers are **fully decoupled** through `raw/` markdown files. You can fetch without compiling, or manually clip articles into `raw/clipped/` for the LLM to process later.

---

## 📂 Knowledge Base Structure

```
kb/
├── _index.md                    # Top-level navigation
│
├── wiki/                        # 🤖 Agent's Domain — auto-compiled, auto-maintained
│   ├── _index.md                # Global lookup table (grep-friendly, one row per item)
│   ├── items/
│   │   ├── papers/<topic>/      # Academic papers, by research area
│   │   ├── articles/<topic>/    # Blog posts, podcasts, analyses
│   │   └── news/<topic>/        # Events, incidents, announcements
│   ├── topics/                  # Cross-kind aggregation (ai-safety.md, agents.md, ...)
│   └── sources/                 # Per-source tracking (arxiv.md, hackernews.md, ...)
│
├── notes/                       # 👤 Human's Domain — your personal space
│   ├── ideas/_index.md          # Idea backlog (Agent appends, you organize)
│   └── journal/                 # Personal notes (Agent never touches)
│
└── daily/                       # 📰 Daily digests
    └── 2026-04-04.md            # Cross-source trend analysis + curated highlights
```

### Ownership Model

| Area | Agent | Human |
|------|-------|-------|
| `wiki/**` | Full read/write | Read-only (changes via conversation) |
| `notes/ideas/_index.md` | Appends new ideas | Edits, archives, organizes |
| `notes/**` (everything else) | Never touches | Full ownership |
| `daily/**` | Generates digests | Read-only |

This clear separation means: the agent can aggressively maintain the wiki without ever risking your personal notes, and you can freely edit your notes without breaking the agent's indexes.

---

## 🔍 Agent Interaction Patterns

AutoWiki's LLM agent doesn't just compile — it **interacts**:

### Real-Time Write-Back

| When You... | The Agent... |
|---|---|
| Express a new idea or insight | Appends it to `notes/ideas/_index.md` with source links |
| Comment on a wiki article | Appends timestamped commentary to the item |
| Ask a cross-cutting question | Researches across the wiki, writes a synthesis |
| Discover connections between items | Updates `## Related` sections and topic pages |
| Say "remember this" or "this is important" | Immediately captures to the ideas index |

### Three-Level Index System

The agent maintains a **grep-friendly** index hierarchy for fast retrieval:

1. **`kb/_index.md`** — Landing page with navigation links
2. **`wiki/_index.md`** — One-row-per-item lookup table (optimized for `grep`)
3. **Kind/Topic indexes** — `papers/_index.md`, `topics/ai-safety.md`, etc.

Any item can be located in ≤2 file reads. The flat lookup table means `grep "agents" wiki/_index.md` finds everything instantly — no vector DB needed.

---

## 📡 Data Sources

AutoWiki fetches from multiple source types out of the box:

| Source Type | How It Works | Example |
|---|---|---|
| **Web pages** | Playwright browser → trafilatura extraction | Hacker News, LessWrong |
| **RSS feeds** | Standard RSS/Atom parser | Blog feeds, newsletters |
| **arXiv** | papers.cool listings + arXiv API | cs.AI daily papers |
| **Deep fetch** | Follow outlinks from list pages, prioritized by your interests | HN → linked articles |
| **Social feeds** | Profile page fetching | @karpathy on X |
| **Web Clipper** | Manual save via Obsidian Web Clipper → `raw/clipped/` | Any webpage |

Configure sources in `feeds.yaml`:

```yaml
sources:
  - url: https://news.ycombinator.com
    note: "AI and startup posts only"
    deep: true          # Follow outlinks for full articles
    deep_max: 10

  - url: https://papers.cool/arxiv/cs.AI
    note: "Top 10 papers matching my interests daily"

interests:
  - "AI / LLM / Agent / Safety"
  - "Startups and product design"
```

---

## 🛠 Skills (Claude Code Commands)

| Skill | Purpose |
|---|---|
| `/feed` | Full pipeline: fetch → compile → digest |
| `/fetch` | Collect content from all configured sources |
| `/kb compile` | Compile raw data into wiki entries |
| `/kb digest` | Generate daily digest with highlights and trends |
| `/kb idea` | Quick-capture an idea to your notes |
| `/kb search` | Search across the knowledge base |
| `/kb lint` | Health check: find broken links, missing tags, stale data |
| `/watch` | Add a new URL source — auto-analyzes and recommends focus |
| `/summary` | Summarize current discussion back into the knowledge base |

---

## 🧰 Tech Stack

| Component | Technology |
|---|---|
| Package manager | [uv](https://github.com/astral-sh/uv) |
| Browser automation | [Playwright](https://playwright.dev/) |
| Content extraction | trafilatura → readability → innerText (fallback chain) |
| LLM agent | [Claude Code](https://claude.ai/code) |
| Knowledge base format | Markdown + YAML frontmatter + Obsidian wikilinks |
| Reading UI | [Obsidian](https://obsidian.md/) |
| Social feed tracking | [follow-builders](https://github.com/nichochar/follow-builders) (git submodule) |

---

## 📖 Why This Architecture?

**Why Markdown, not a database?**
LLMs work natively with text files. No ORM, no schema migrations, no query language to learn. `grep` is the only search tool needed at this scale. And Obsidian renders it beautifully.

**Why Claude Code as the compiler?**
The knowledge base layer has **zero Python write code**. The LLM uses Claude Code's built-in `Read`, `Write`, `Edit`, `Grep`, and `Glob` tools to directly manipulate markdown files. This means the "compiler" is the LLM itself — it can adapt its summarization, tagging, and linking strategies without code changes.

**Why separate Agent/Human domains?**
Without clear ownership boundaries, either the agent overwrites your notes or you break the agent's indexes. AutoWiki solves this: `wiki/` is the agent's territory (auto-maintained, never manually edited), `notes/` is yours (the agent only appends ideas when you express them). Both are visible in the same Obsidian vault.

**Why not RAG?**
At the scale of a personal knowledge base (~100s of articles, ~400K words), a well-maintained index file + grep outperforms vector search. The LLM auto-maintains these indexes, so retrieval stays fast without embedding pipelines. This matches Karpathy's experience: *"I thought I had to reach for fancy RAG, but the LLM has been pretty good about auto-maintaining index files."*

---

## 🗺 Roadmap

- [x] Multi-source fetch pipeline (web, RSS, arXiv, social, Web Clipper)
- [x] LLM-compiled wiki with three-level indexing
- [x] Daily digest generation with cross-source trend analysis
- [x] Agent/Human domain separation
- [x] Real-time idea capture and write-back
- [ ] Weekly/monthly synthesis reports
- [ ] Marp slide generation from wiki content
- [ ] Synthetic data generation + fine-tuning (per Karpathy's "further explorations")
- [ ] Multi-user support with shared wiki + private notes
- [ ] Plugin system for custom fetchers

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

<div align="center">

**AutoWiki** — *Your LLM compiles a wiki. Your knowledge compounds.*

<sub>Inspired by <a href="https://x.com/karpathy/status/1911101737498091651">Karpathy's LLM Knowledge Base</a> pattern</sub>

</div>
