# Rename: ohmyfeed → AutoWiki

**Date:** 2026-04-05
**Status:** Approved
**Scope:** Full project rename from "ohmyfeed" to "autowiki" (Python package) / "AutoWiki" (display name)

## Motivation

项目的核心价值已从 "feed aggregation" 演进为 "LLM-driven personal knowledge base"。新名字 AutoWiki 直接传达了核心概念：自动编译和维护一个个人知识 wiki。

**New description:** *"LLM-driven personal knowledge base — auto-compile your feeds into an Obsidian wiki"*

## Naming Convention

| Context | Format | Example |
|---------|--------|---------|
| Python 包名 | `autowiki` (lowercase) | `from autowiki.cli import main` |
| CLI 命令 | `autowiki` (lowercase) | `uv run autowiki fetch` |
| pyproject.toml name | `autowiki` | `name = "autowiki"` |
| 显示名 / 文档标题 | `AutoWiki` (CamelCase) | "AutoWiki Knowledge Base" |
| Obsidian 签名 | `AutoWiki` | "*由 AutoWiki 自动生成*" |

## 执行分两步

### Step 1：代码 + 配置层（原子完成）

必须一起改——任何一处遗漏都会导致 import 错误。

#### 1.1 Python 包目录

```
src/ohmyfeed/  →  src/autowiki/
```

目录重命名，内部所有 `.py` 文件不变（仅 import 路径变化）。

#### 1.2 pyproject.toml

```toml
[project]
name = "autowiki"
description = "LLM-driven personal knowledge base — auto-compile your feeds into an Obsidian wiki"

[project.scripts]
autowiki = "autowiki.cli:main"

[tool.hatch.build.targets.wheel]
packages = ["src/autowiki"]
```

#### 1.3 CLI 入口 (cli.py)

- `prog="ohmyfeed"` → `prog="autowiki"`
- 所有 `[ohmyfeed]` print 前缀 → `[autowiki]`
- `"""CLI entry point for ohmyfeed."""` → `"""CLI entry point for autowiki."""`
- 内部 import：`from ohmyfeed.xxx` → `from autowiki.xxx`

#### 1.4 所有 Python import（14 个 test 文件）

全局替换：
- `from ohmyfeed.` → `from autowiki.`
- `import ohmyfeed.` → `import autowiki.`
- `patch("ohmyfeed.` → `patch("autowiki.`

涉及文件：
- `tests/test_fetch_pipeline.py`
- `tests/test_fetcher_rss.py`
- `tests/test_discovery.py`
- `tests/test_ingest.py`
- `tests/test_follow_builders.py`
- `tests/test_config.py`
- `tests/test_html_generator.py`
- `tests/test_models.py`
- `tests/test_extractor.py`

#### 1.5 test 数据中的品牌文字

- `tests/test_html_generator.py` 中的 `ohmyfeed 日报` → `AutoWiki 日报`
- `tests/test_html_generator.py` 中的 `由 ohmyfeed 自动生成` → `由 AutoWiki 自动生成`

#### 1.6 重装包

```bash
uv sync  # 安装新的 autowiki 包
uv run pytest  # 验证所有测试通过
```

#### 1.7 CLAUDE.md

全文更新：
- 所有 `ohmyfeed` → `autowiki`（命令、路径引用）
- 所有 `ohmyfeed` → `AutoWiki`（标题、描述性文字）
- 项目简介重写：强调 LLM knowledge base 而非 feed aggregation
- 命令示例全部更新
- 架构图引用更新

#### 1.8 .claude/skills（6 个文件）

| Skill | 文件 | 改动 |
|-------|------|------|
| fetch | `.claude/skills/fetch/SKILL.md` | 描述文字 + 命令 |
| kb | `.claude/skills/kb/SKILL.md` | 描述文字 |
| feed | `.claude/skills/feed/SKILL.md` | 标题 + 描述 + 命令 |
| watch | `.claude/skills/watch/SKILL.md` | 描述 + import 路径 |
| summary | `.claude/skills/summary/SKILL.md` | 描述文字 |
| skill-creator | `.claude/skills/skill-creator/SKILL.md` | 检查，可能无需改动 |

#### 1.9 .claude/scheduled_tasks.json

- `uv run ohmyfeed fetch` → `uv run autowiki fetch`
- 注：工作目录 `/Users/zhangyi/ohmyfeed` 保留不变（是本地 clone 路径，暂不改）

### Step 2：知识库内容层（增量更新）

不影响功能，更新 Obsidian 中用户可见的品牌文字。

#### 2.1 需更新的 kb 文件

| 文件 | 改动 |
|------|------|
| `kb/_index.md` | 标题 "ohmyfeed Knowledge Base" → "AutoWiki Knowledge Base" |
| `kb/wiki/items/articles/llm/karpathy-llm-wiki.md` | "ohmyfeed 的对照" / "ohmyfeed 正是" → "AutoWiki" |
| `kb/wiki/items/articles/agents/mintlify-vfs-rag.md` | "与 ohmyfeed 的关联" / "ohmyfeed 的 kb/" → "AutoWiki" |
| `kb/wiki/items/papers/agents/memory-forgetting-agents.md` | "ohmyfeed 这类" → "AutoWiki 这类" |
| `kb/daily/2026-04-04.md` | 签名 "由 ohmyfeed 自动生成" → "由 AutoWiki 自动生成" |

#### 2.2 保持不变（历史记录）

- `docs/superpowers/plans/2026-04-04-ohmyfeed-decouple.md` — 历史 spec，保留原样
- `output/2026-04-03.md` — 已生成的旧日报，保留原样

## 不在范围内

- **GitHub repo 名**：暂不改，保持 `zy20031230/ohmyfeed.git`
- **本地目录名**：`/Users/zhangyi/ohmyfeed/` 保持不变
- **git remote URL**：保持不变
- **.venv**：`uv sync` 会自动处理旧的 `ohmyfeed-0.1.0.dist-info`

## 验证标准

1. `uv run autowiki fetch --help` 正常输出
2. `uv run autowiki kb compile --help` 正常输出
3. `uv run pytest` 全部通过
4. `grep -r "ohmyfeed" src/ tests/ .claude/skills/ CLAUDE.md pyproject.toml` 返回空（Step 1 完成后）
5. `grep -r "ohmyfeed" kb/` 返回空（Step 2 完成后）
