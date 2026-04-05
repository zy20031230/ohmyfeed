# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

AutoWiki 是一个 **LLM-driven 个人知识库系统**，用户的 IDE 界面是 Obsidian。

核心理念（参考 Karpathy 的 LLM Knowledge Base 模式）：
- 原始数据从多个信息源采集到 `raw/` 目录
- LLM 增量"编译"一个 wiki——即 `kb/` 目录下的 `.md` 文件集合
- wiki 包含摘要、反向链接、概念分类、文章互联
- 用户通过 Obsidian 浏览 raw 数据、编译后的 wiki、以及派生的可视化内容
- 用户的探索和提问会"累积"回知识库，使其持续增强

系统分为两个解耦的层：

1. **Web Fetch（采集层）**：定时从配置的信息源抓取内容，原始数据保存到 `raw/`,
2. **Knowledge Base（知识库层）**：LLM 读取 raw/，提炼后存入 `kb/`，以 Obsidian markdown 格式组织

两层通过 `raw/` 目录中的 `.md` 文件解耦。整个项目根目录是一个 Obsidian vault，所有 `[[wikilinks]]` 都应在 Obsidian 中可用。

**kb/ 架构**：wiki/（Agent 维护的编译知识）+ notes/（人类笔记和 idea）+ daily/（日报），纯 markdown 无 Python 写入层。详见 `docs/superpowers/specs/2026-04-04-kb-architecture-design.md`。

## 用户环境

- **IDE**：Obsidian（不是代码编辑器）。用户在 Obsidian 中查看 raw/、kb/、daily/ 的所有内容
- **Web Clipper**：用户通过 Obsidian Web Clipper 手动裁剪网页到 `raw/clipped/`（或 `raw/Clippings/`），LLM 负责处理和编入 kb
- **输出格式**：所有输出应为 Obsidian 可渲染的 markdown（支持 wikilinks、callouts、frontmatter、embeds）
- **图片**：下载到本地以便 LLM 引用，路径相对于 vault 根目录
- **可视化**：可以生成 Marp 幻灯片、matplotlib 图表等，用户在 Obsidian 中查看

## 常用命令

```bash
# 依赖安装
uv sync
uv run playwright install chromium
git submodule update --init && cd vendor/follow-builders/scripts && npm install

# 运行 fetch 管线
uv run autowiki fetch                    # 抓取所有源（含 deep fetch + follow-builders）
uv run autowiki fetch --date 2026-04-04  # 指定日期

# 知识库操作（仅扫描报告，实际写入由 Claude Code 直接完成）
uv run autowiki kb compile --date 2026-04-04  # 报告 raw/ 中待编译的条目数
uv run autowiki kb ingest                      # 报告 raw/clipped/ 中的 Web Clipper 内容

# 本地浏览
uv run autowiki serve            # 启动 HTTP 服务器查看 output/
```

## 架构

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

/feed skill = /fetch → /kb compile → /kb digest（串联入口）
```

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

### raw/*.md 数据合约

所有写入 raw/ 的文件必须遵循此 frontmatter 格式：

```yaml
---
title: "..."
url: https://...
source_url: https://...
source_type: web|rss|arxiv|social|follow-builders|clipped
fetched_at: ISO8601
note: "可选"
---
```

### 关键模块

- `src/autowiki/fetchers/deep.py`：列表页深度抓取（跟进外链 + 兴趣优先级排序）
- `src/autowiki/fetchers/follow_builders.py`：调用 Node.js CLI → JSON → FetchedItem
- `src/autowiki/kb/compiler.py`：仅包含路径常量（kb/ 由 Claude Code 直接管理）
- `src/autowiki/kb/ingest.py`：扫描 raw/ 和 raw/clipped/ 中未处理的内容
- `src/autowiki/extractor.py`：内容提取 fallback 链（trafilatura → readability → innerText）

## Skills（Claude Code slash commands）

| Skill | 触发 | 职责 |
|-------|------|------|
| `/fetch` | 采集 | 运行 fetch pipeline，生成 `_browse.md` 快速浏览摘要 |
| `/kb` | 知识库 | compile / digest / idea / comment / search / lint（纯 markdown 操作，无 Python 写入）|
| `/feed` | 串联 | fetch → kb compile → kb digest |
| `/watch` | 添加源 | 给 URL，自动分析内容推荐关注点，加入 feeds.yaml |
| `/summary` | 讨论总结 | 把浏览和讨论内容写回 raw/ 的 markdown，累积进知识库 |

## LLM 作为知识库维护者的原则

- **kb/wiki/ 是 LLM 的领地**：LLM 用 Write/Edit 直接写 markdown，无 Python 中间层
- **kb/notes/ 是人类的领地**：LLM 只追加 idea 到 `notes/ideas/_index.md`，不碰其他 notes 文件
- **实时累积**：对话中发现 idea 或产生评论时立即写入 kb/，不等下一次 compile
- **三层索引**：`kb/_index.md` → `wiki/_index.md`（grep 表）→ kind/topic `_index.md`
- **索引自动维护**：每次写入 item 后同步更新相关索引、topic 页、source 页
- **健康检查**：通过 `/kb lint` 发现孤立条目、断链、缺失关联，增量清理

## 写作规范

- 所有摘要和总结使用**中文**，技术术语和论文标题保留英文
- arxiv 论文总结格式：三句话——问题（scope）、动机（motivation）、结论（conclusion）
- 论坛内容讨论(e.g., HN) 总结需包含社区讨论角度，不只是复述标题
- 严格按用户兴趣排序，低价值的内容直接跳过（不要有 "Other" 分类）
- kb/ 中使用 `[[wikilinks]]` 互联，`[[slug|Display Text]]` 可读标签


## 注意事项

- `vendor/follow-builders/` 是 git submodule，需要 Node.js 运行时
- `raw/clipped/` 和 `raw/Clippings/` 是 Web Clipper 的 inbox，处理后标记 `ingested: true`
- 必要情况下使用 Obsidian skills
- "深入了解"意味着去原始网页抓取完整内容（用 curl + trafilatura），不要只用已有 raw 数据
