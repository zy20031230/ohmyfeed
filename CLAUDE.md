# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

ohmyfeed 是一个个人智能信息聚合系统，分为两个解耦的层：

1. **Web Fetch（采集层）**：定时从配置的信息源抓取内容，所有原始数据保存到 `raw/` 目录
2. **Knowledge Base（知识库层）**：LLM 读取 raw/ 中的原始数据，提炼后存入 `kb/` 目录，以 Obsidian markdown 格式组织

两层通过 `raw/` 目录中的 `.md` 文件解耦。整个项目根目录是一个 Obsidian vault，所有 `[[wikilinks]]` 都应在 Obsidian 中可用。

**当前状态**：kb/ 的文件组织方式仍在探索中（items/topics/sources 三层结构），可能需要迭代。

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

/feed skill = /fetch → /kb compile → /kb digest（串联入口）
```

### 数据流

1. `feeds.yaml` 定义信息源 → `fetch_pipeline.py` 调度各 fetcher
2. 每个 fetcher 产出 `FetchedItem` → 写入 `raw/YYYY-MM-DD/*.md`（标准 frontmatter 格式）
3. `deep: true` 的源（如 HN）会跟进外链抓取文章正文，按兴趣关键词排序优先级
4. `follow-builders` 通过 Node.js 子进程调用 `vendor/follow-builders/scripts/prepare-digest.js`，获取 X/Twitter + 播客 + 博客的 JSON feed
5. LLM（Claude）读取 raw/ → 筛选、总结、打标签 → 通过 `kb.compiler` API 写入 kb/
6. 日报生成到 `daily/YYYY-MM-DD.md`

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
| `/summary` | 讨论总结 | 把浏览和讨论内容写入 raw/ 的 markdown |

## 写作规范

- 所有摘要和总结使用**中文**，技术术语和论文标题保留英文
- arxiv 论文总结格式：三句话——问题（scope）、动机（motivation）、结论（conclusion）
- HN 总结需包含社区讨论角度，不只是复述标题
- 严格按用户兴趣过滤，不相关的内容直接跳过（不要有 "Other" 分类）
- kb/ 中使用 `[[wikilinks]]` 互联，`[[slug|Display Text]]` 可读标签

## 注意事项

- Playwright 代理需要拆分 username/password（`_get_proxy()` in browser.py），不能直接传 `user:pass@host` URL
- `vendor/follow-builders/` 是 git submodule，需要 Node.js 运行时
- `raw/clipped/` 是 Obsidian Web Clipper 的 inbox，处理后标记 `ingested: true`
- 使用 Obsidian 系列工具（obsidian-cli, obsidian-markdown）处理 vault 相关操作
