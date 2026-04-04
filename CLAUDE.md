# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

ohmyfeed 是一个 **LLM-driven 个人知识库系统**，用户的 IDE 界面是 Obsidian。

核心理念（参考 Karpathy 的 LLM Knowledge Base 模式）：
- 原始数据从多个信息源采集到 `raw/` 目录
- LLM 增量"编译"一个 wiki——即 `kb/` 目录下的 `.md` 文件集合
- wiki 包含摘要、反向链接、概念分类、文章互联
- 用户通过 Obsidian 浏览 raw 数据、编译后的 wiki、以及派生的可视化内容
- **LLM 写入和维护 wiki 的所有数据，用户很少直接编辑**
- 用户的探索和提问会"累积"回知识库，使其持续增强

系统分为两个解耦的层：

1. **Web Fetch（采集层）**：定时从配置的信息源抓取内容，原始数据保存到 `raw/`
2. **Knowledge Base（知识库层）**：LLM 读取 raw/，提炼后存入 `kb/`，以 Obsidian markdown 格式组织

两层通过 `raw/` 目录中的 `.md` 文件解耦。整个项目根目录是一个 Obsidian vault，所有 `[[wikilinks]]` 都应在 Obsidian 中可用。

**当前状态**：kb/ 的文件组织方式仍在探索中，可能需要迭代，这个文件可能时常需要更改。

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
uv run ohmyfeed fetch                    # 抓取所有源（含 deep fetch + follow-builders）
uv run ohmyfeed fetch --date 2026-04-04  # 指定日期

# 知识库操作
uv run ohmyfeed kb compile --date 2026-04-04  # 扫描 raw/ 中待编译的条目
uv run ohmyfeed kb ingest                      # 扫描 raw/clipped/ 中的 Web Clipper 内容
uv run ohmyfeed kb rebuild-index               # 重建 kb/_index.md

# 测试
uv run pytest tests/ -v          # 全部测试
uv run pytest tests/test_models.py::test_source_type_follow_builders -v  # 单个测试

# 本地浏览
uv run ohmyfeed serve            # 启动 HTTP 服务器查看 output/
```

## 架构

```
Layer 1: Fetch (/fetch skill)            Layer 2: KB (/kb skill)
┌──────────────────────────┐            ┌────────────────────────┐
│ fetchers/browser.py      │            │ kb/compiler.py         │
│ fetchers/rss.py          │ → raw/ →   │ kb/ingest.py           │ → kb/ + daily/
│ fetchers/arxiv.py        │    ↑       │                        │
│ fetchers/deep.py         │    │       └────────────────────────┘
│ fetchers/follow_builders.py│   │
└──────────────────────────┘    │
                                │
                     Web Clipper → raw/clipped/
                     User Q&A → raw/ (via /summary)

/feed skill = /fetch → /kb compile → /kb digest（串联入口）
```

### 数据流

1. `feeds.yaml` 定义信息源 → `fetch_pipeline.py` 调度各 fetcher
2. 每个 fetcher 产出 `FetchedItem` → 写入 `raw/YYYY-MM-DD/*.md`（标准 frontmatter 格式）
3. `deep: true` 的源（如 HN）会跟进外链抓取文章正文，按兴趣关键词排序优先级
4. `follow-builders` 通过 Node.js 子进程调用 `vendor/follow-builders/scripts/prepare-digest.js`
5. LLM（Claude）读取 raw/ → 筛选、总结、打标签 → 通过 `kb.compiler` API 写入 kb/
6. 用户的探索和讨论通过 `/summary` 写回 raw/，下次 compile 时编入 kb/
7. 日报生成到 `daily/YYYY-MM-DD.md`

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

- `src/ohmyfeed/fetchers/deep.py`：列表页深度抓取（跟进外链 + 兴趣优先级排序）
- `src/ohmyfeed/fetchers/follow_builders.py`：调用 Node.js CLI → JSON → FetchedItem
- `src/ohmyfeed/kb/compiler.py`：ensure_item / update_topic / update_source / rebuild_index
- `src/ohmyfeed/kb/ingest.py`：扫描 raw/ 和 raw/clipped/ 中未处理的内容
- `src/ohmyfeed/extractor.py`：内容提取 fallback 链（trafilatura → readability → innerText）

## Skills（Claude Code slash commands）

| Skill | 触发 | 职责 |
|-------|------|------|
| `/fetch` | 采集 | 运行 fetch pipeline，生成 `_browse.md` 快速浏览摘要 |
| `/kb` | 知识库 | compile / digest / ingest / search / lint |
| `/feed` | 串联 | fetch → kb compile → kb digest |
| `/watch` | 添加源 | 给 URL，自动分析内容推荐关注点，加入 feeds.yaml |
| `/summary` | 讨论总结 | 把浏览和讨论内容写回 raw/ 的 markdown，累积进知识库 |

## LLM 作为知识库维护者的原则

- **kb/ 是 LLM 的领地**：用户在 Obsidian 中只读浏览，LLM 负责写入和维护
- **探索即积累**：用户的每次提问和讨论都应通过 `/summary` 写回 raw/，最终编入 kb/
- **索引自动维护**：LLM 维护 `_index.md`、topic 文件、source 文件、反向链接
- **健康检查**：通过 `/kb lint` 发现孤立条目、断链、缺失关联，增量清理和增强
- **输出多样性**：除了 markdown 文本，可以输出 Marp 幻灯片、图表等可视化，都存入 vault 在 Obsidian 中查看

## 写作规范

- 所有摘要和总结使用**中文**，技术术语和论文标题保留英文
- arxiv 论文总结格式：三句话——问题（scope）、动机（motivation）、结论（conclusion）
- HN 总结需包含社区讨论角度，不只是复述标题
- 严格按用户兴趣过滤，不相关的内容直接跳过（不要有 "Other" 分类）
- kb/ 中使用 `[[wikilinks]]` 互联，`[[slug|Display Text]]` 可读标签
- "深入了解"意味着去原始网页抓取完整内容（用 curl + trafilatura），不要只用已有 raw 数据

## 注意事项

- Playwright 代理需要拆分 username/password（`_get_proxy()` in browser.py/deep.py），不能直接传 `user:pass@host` URL
- `vendor/follow-builders/` 是 git submodule，需要 Node.js 运行时
- `raw/clipped/` 和 `raw/Clippings/` 是 Web Clipper 的 inbox，处理后标记 `ingested: true`
- 使用 Obsidian 系列工具（obsidian-cli, obsidian-markdown）处理 vault 相关操作
