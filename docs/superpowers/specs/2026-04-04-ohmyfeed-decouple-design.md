# ohmyfeed 解耦设计：Web Fetch + Knowledge Base

> Date: 2026-04-04
> Status: Approved

## Problem

当前 ohmyfeed 的信息采集和知识库编译耦合在一个 `/feed` skill 里。新增数据源类型（follow-builders、Web Clipper）时改动面大，且知识库无法独立接收非自动采集的内容。

## Goal

将 ohmyfeed 解耦为两个独立层：

1. **Layer 1 — Web Fetch（采集器）**：自动抓取各类信息源，输出标准 markdown 到 `raw/`
2. **Layer 2 — Knowledge Base（知识库）**：读取 `raw/` 中的 markdown，编译到 `kb/`，生成日报到 `daily/`

两层通过 `raw/` 目录中的 `.md` 文件格式解耦。`/feed` skill 保留为串联入口。

## Architecture

```
/fetch skill                              /kb skill
┌──────────────────────────┐             ┌──────────────────────────┐
│ fetchers/browser.py      │             │ kb/ingest.py             │
│ fetchers/rss.py          │──→ raw/ ──→ │ kb/compiler.py (现有)    │
│ fetchers/arxiv.py        │    ↑        │ kb/digest.py             │
│ fetchers/follow_builders.py│   │        │                          │
│                          │    │        │ /kb compile              │
│                          │    │        │ /kb search               │
│                          │    │        │ /kb lint                 │
│                          │    │        │ /kb ingest               │
└──────────────────────────┘    │        └──────────────────────────┘
                                │
                     Web Clipper → raw/clipped/

/feed skill = /fetch → /kb compile → /kb digest (串联)
```

## Directory Structure Changes

```
src/ohmyfeed/
├── fetchers/                  # 新：从顶层 fetcher_*.py 重构而来
│   ├── __init__.py            # 公共导出
│   ├── base.py                # BaseFetcher 协议 + 通用工具
│   ├── browser.py             # ← fetcher_browser.py
│   ├── rss.py                 # ← fetcher_rss.py
│   ├── arxiv.py               # ← fetcher_arxiv.py
│   └── follow_builders.py     # 新：调用 follow-builders CLI
├── kb/                        # 新：从 compiler.py 演化
│   ├── __init__.py
│   ├── compiler.py            # ← 现有 compiler.py（移入子包）
│   ├── ingest.py              # 新：扫描 raw/ + raw/clipped/，发现未处理的内容
│   └── digest.py              # 新：日报生成的 Python 辅助（HTML 生成等）
├── cli.py                     # 扩展：增加子命令 fetch / kb
├── config.py                  # 现有
├── models.py                  # 现有（可能扩展 SourceType 枚举）
├── discovery.py               # 现有
├── fetch_pipeline.py          # 重构：调用 fetchers/ 子包
├── html_generator.py          # 现有
├── screenshot.py              # 现有
└── serve.py                   # 现有

vendor/
└── follow-builders/           # git submodule

raw/
├── YYYY-MM-DD/                # 自动采集（按日期）
└── clipped/                   # Web Clipper 手动 clip inbox

.claude/skills/
├── fetch.md                   # /fetch skill
├── kb.md                      # /kb skill
└── feed.md                    # /feed skill（串联入口，重写）
```

## Data Contract: `raw/*.md` Format

所有 fetcher 和 Web Clipper 产出的 markdown 必须遵循此格式，kb 层只认这个合约：

```yaml
---
title: "文章/论文/推文标题"
url: https://original-url
source_url: https://source-feed-url
source_type: web|rss|arxiv|social|follow-builders|clipped
fetched_at: 2026-04-04T14:30:00+08:00
note: "可选：源的备注"
images: ["可选：图片路径列表"]
screenshot: "可选：截图路径"
---

# Title

Content body in markdown...

## Outlinks

- https://...
```

现有 `FetchedItem.to_markdown()` 已基本符合此格式，需要：
- 在 `SourceType` 枚举中增加 `FOLLOW_BUILDERS = "follow-builders"` 和 `CLIPPED = "clipped"`
- Web Clipper 模板需配置输出匹配此 frontmatter 格式

## Component Details

### 1. `fetchers/follow_builders.py`

职责：调用 follow-builders CLI，将输出转为标准 raw markdown。

```
流程：
1. 检查 vendor/follow-builders/ 是否存在（git submodule）
2. 检查 node_modules 是否存在，否则运行 npm install
3. 运行 node scripts/prepare-digest.js，捕获 stdout JSON
4. 解析 JSON（包含 feedX、feedPodcasts、feedBlogs 三个 feed）
5. 每条内容转为 FetchedItem（source_type=FOLLOW_BUILDERS）
6. 写入 raw/YYYY-MM-DD/ 目录
```

依赖：Node.js 运行时（用户机器上已有）。

### 2. `kb/ingest.py`

职责：扫描 `raw/` 目录，发现未被 kb 处理的新内容。

```
流程：
1. 扫描 raw/YYYY-MM-DD/*.md 和 raw/clipped/*.md
2. 读取每个 .md 的 frontmatter
3. 与 kb/ 已有 items 对比（按 url 去重）
4. 返回待处理的 FetchedItem 列表
5. 对 raw/clipped/ 中已处理的文件：
   - 在 frontmatter 加 ingested: true
   - 或移到 raw/clipped/processed/
```

### 3. `kb/digest.py`

职责：日报生成的 Python 辅助函数。

现有日报由 Claude 直接生成 markdown，此模块提供：
- HTML 生成（从现有 `html_generator.py` 调用）
- 日报文件路径管理
- 模板渲染辅助

### 4. Skill Definitions

#### `/fetch` skill (`fetch.md`)

```
命令：
  /fetch           — 运行所有 fetcher，写入 raw/YYYY-MM-DD/
  /fetch add <URL> — 添加新源到 feeds.yaml
  /fetch sources   — 列出当前源
  /fetch explore   — 发现新源推荐
```

#### `/kb` skill (`kb.md`)

```
命令：
  /kb compile      — 扫描 raw/，编译新内容到 kb/
  /kb ingest       — 仅扫描 raw/clipped/，处理手动 clip
  /kb digest       — 生成今日日报到 daily/
  /kb search <q>   — 搜索知识库
  /kb lint         — 健康检查（孤立 item、断链等）
```

#### `/feed` skill (`feed.md`)

```
命令：
  /feed            — 串联：fetch → kb compile → kb digest
  /feed profile    — 查看/编辑用户画像
```

### 5. follow-builders Git Submodule

```bash
git submodule add https://github.com/zarazhangrui/follow-builders.git vendor/follow-builders
```

- 作为 git submodule 管理，随 ohmyfeed repo 一起 clone
- `fetcher_follow_builders.py` 在运行时检查 `vendor/follow-builders/scripts/node_modules/`，必要时自动 `npm install`

### 6. Web Clipper 配置

用户需要在 Obsidian Web Clipper 中：
1. 设置保存目标文件夹为 `raw/clipped/`（相对于 vault 根目录）
2. 配置 clip 模板，确保 frontmatter 包含 `source_type: clipped`、`url`、`title`、`fetched_at`

提供一个 Web Clipper 模板配置示例供用户导入。

## Migration Plan

重构是增量式的，不破坏现有功能：

1. 创建 `src/ohmyfeed/fetchers/` 子包，移入现有 fetcher 文件（保持现有导入兼容）
2. 创建 `src/ohmyfeed/kb/` 子包，移入 `compiler.py`
3. 添加 `fetchers/follow_builders.py`
4. 添加 `kb/ingest.py`
5. 更新 `fetch_pipeline.py` 使用新的 fetchers 子包
6. 更新 `cli.py` 增加子命令
7. 添加 git submodule
8. 重写三个 skill 文件
9. 更新 `models.py` 的 `SourceType` 枚举
10. 创建 `raw/clipped/` 目录和 `.gitkeep`

## Testing

- 现有测试迁移到新的模块路径
- 新增：`fetcher_follow_builders.py` 的 JSON 解析测试
- 新增：`kb/ingest.py` 的扫描与去重测试
- 新增：端到端测试——mock raw/ 数据 → compile → 验证 kb/ 输出

## Out of Scope (Future)

- 增强版知识库结构（concepts/、反向链接、Q&A）
- 自动化 Web Clipper（文件监听 hook）
- follow-builders 的 Telegram/email 推送集成
- 知识库搜索引擎（Karpathy 提到的 vibe-coded search engine）
