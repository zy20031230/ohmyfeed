# ohmyfeed — 个人智能信息流系统

> 设计文档 · 2026-04-03

## 概述

ohmyfeed 是一个基于 Claude Code 的个人信息流聚合与智能分析工具。用户给出任意 URL，系统自动抓取、筛选、总结，生成带有深度洞察的每日信息摘要。

**核心理念：URL 优先，零门槛。** 用户不需要了解 RSS，只需贴一个网址加一句话描述，系统自动判断最佳抓取策略。

## 架构

### 技术路线：Claude Code 原生方案

以 Claude Code 为智能引擎，Python + Playwright 做数据抓取，Claude 做分析总结。

```
用户给出 URL
     │
     ▼
┌──────────────────────┐
│  源类型探测            │
│  RSS? 社交媒体? 网页?  │───→ 选择最佳抓取方式
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  数据抓取 (Python)    │
│  • feedparser (RSS)  │
│  • Playwright (网页)  │
│  • 图片下载 + 截图     │
│  • 外链发现 (1 层)    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  标准化 JSON 中间层    │
│  data/raw/日期/       │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Claude Code 智能分析  │
│  • 画像驱动筛选排序    │
│  • 逐篇摘要           │
│  • 跨源深度洞察        │
│  • 新源推荐           │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  输出生成              │
│  • Markdown 日报      │
│  • HTML 可视化站点     │
│  • git commit 归档    │
└──────────────────────┘
```

### 关键技术选型

| 组件 | 选型 | 理由 |
|------|------|------|
| 浏览器引擎 | Playwright (无头模式) | 支持 JS 渲染、无限滚动、登录态、截图，一套覆盖所有场景 |
| RSS 解析 | feedparser | Python 生态最成熟的 RSS 解析库 |
| 正文提取 | readability-lxml 或 trafilatura | 从网页 HTML 中提取正文，去除广告和导航噪音 |
| 智能分析 | Claude Code 自身 | 直接复用用户的 Claude Code 环境，无需额外 API 配置 |
| 依赖管理 | pyproject.toml + uv | 现代 Python 项目管理 |

## 信息源配置

### feeds.yaml

用户唯一需要维护的配置文件。每个源只需 `url` + `note`。

```yaml
sources:
  # 博客 — 系统自动检测 RSS 或 Playwright 抓取
  - url: https://paulgraham.com
    note: "Paul Graham 的最新文章"

  - url: https://blog.samaltman.com
    note: "Sam Altman 的博客"

  # 新闻聚合 — Playwright 浏览 + Claude 按兴趣筛选
  - url: https://news.ycombinator.com
    note: "只关注 AI、创业相关的帖子"

  # 社交媒体 — Playwright 模拟浏览
  - url: https://twitter.com/karpathy
    note: "Karpathy 关于 AI 的观点"

  # 任意网页 — 定期检查新内容
  - url: https://openai.com/blog
    note: "OpenAI 官方博客更新"

  - url: https://www.caixin.com/economy
    note: "财经新闻，帮我用通俗语言解释经济概念"

interests:
  - "AI / LLM / Agent"
  - "创业与产品设计"
  - "科技行业动态"
  - "经济入门（用简单语言解释）"
```

### 源类型智能探测

系统对每个 URL 自动执行探测流程：

1. **检测 RSS/Atom feed** — 检查页面 `<link rel="alternate">` 标签和常见 feed 路径（`/feed`、`/rss`、`/atom.xml`）。找到则用 feedparser 高效拉取。
2. **识别社交媒体** — 匹配已知平台域名（twitter.com、weibo.com、reddit.com 等），使用针对性的 Playwright 浏览策略。
3. **通用网页** — 以上都不匹配时，默认使用 Playwright 打开页面，等待渲染，提取正文。

### 三层信息获取

1. **固定源抓取** — 按 `feeds.yaml` 中配置的 URL 逐一抓取
2. **外链跟进 (1 层)** — Claude 判断抓取内容中哪些外链值得跟进（基于 `note` 和 `interests`），对有价值的链接再深入抓取一层
3. **主动发现** — 基于 `interests` 关键词搜索发现新信息源，推荐给用户

## 用户画像系统

### 设计理念

用 Markdown 文件夹建模用户画像，类似 Claude Code Skills 的组织方式。每个文件描述用户的一个维度，Claude 在分析时将这些文件作为上下文注入。

### 文件结构

```
profiles/
├── identity.md          # 身份：职业、角色、日常工作
├── domains/
│   ├── ai-tech.md       # AI 领域：level: expert
│   ├── product.md       # 产品/创业：level: advanced
│   └── economics.md     # 经济：level: beginner
└── preferences.md       # 阅读偏好：风格、语言、讨厌什么
```

### 画像字段

每个 domain 文件包含：

- **level** — `expert` / `advanced` / `beginner`，决定总结的深度和用词
- **自由文本描述** — 用自然语言描述该领域的兴趣点、关注方向

### 画像作用

| 环节 | 作用 |
|------|------|
| 筛选 | 过滤不匹配兴趣的噪音内容 |
| 排序 | 根据画像判断内容优先级，重要的排前面 |
| 语言 | 不同 level 不同表达（AI 用术语，经济用白话） |
| 发现 | 主动推荐新源时匹配用户画像 |

### 渐进式丰富

可以从一个简单的 `identity.md` 开始使用，随着使用逐步补充其他维度的画像文件。

## 输出格式

### Markdown 日报

每日生成一份结构化 Markdown 文件，包含五个板块：

| 板块 | 内容 | 逻辑 |
|------|------|------|
| 🔴 重点关注 | 2-5 条高优先级内容，展开详细摘要 | Claude 根据画像判定重要性 |
| 📰 今日摘要 | 按领域分类的全量摘要，每条 1-2 句 | 按 interests 分类组织 |
| 🔗 值得跟进 | 从文章中发现的有价值外链 | 外链跟进层的产出 |
| 💡 深度洞察 | 跨源趋势分析 + 可执行建议 | Claude 跨源关联分析 |
| 🆕 新源推荐 | 主动发现的新信息源 | 基于画像匹配推荐 |

**特殊处理：** level 为 beginner 的领域（如经济）自动附"通俗解释"和"对你的影响"。

### 引用源系统

采用 Markdown 脚注式引用，文末统一列出所有引用源：

```markdown
### Claude 4.5 发布 [[1]]

...内容...

## 📎 引用源
[1]: https://anthropic.com/blog/claude-4-5 "Anthropic Blog"
[2]: https://techcrunch.com/yc-w26 "TechCrunch"
```

HTML 版本中引用链接可点击跳转到原文。

### 图片系统

两类图片，统一存储在 `output/assets/日期/` 下：

| 类型 | 来源 | 策略 |
|------|------|------|
| 文章原图 | 文章中的图表、架构图、信息图 | Claude 判断哪些有信息价值，跳过广告和装饰图 |
| 网页截图 | 社交帖子、重要公告页面 | Playwright 自动截图，防内容被删或失效 |

Markdown 使用相对路径引用图片，不依赖外部链接。

### HTML 可视化

生成方式：**静态站点 + 可选本地 server**，共用同一套 HTML/CSS/JS。

**静态站点（基础）：**
- 纯 HTML/CSS/JS 实现，无框架依赖
- 每次日报生成时，Python 脚本将 Markdown 转换为 HTML 页面，并更新 `index.html` 导航
- 双击 `output/index.html` 即可在浏览器中浏览，零依赖
- 可部署到 GitHub Pages 分享

**本地 Web 服务（增强）：**
- `ohmyfeed serve` 启动轻量 Python HTTP server（基于标准库或 FastAPI）
- 提供静态文件服务 + 额外 API 端点
- 额外支持：全文搜索历史日报、实时刷新、高级筛选

**界面布局：**
- 左侧：日期导航（按月分组）、搜索框、分类标签筛选
- 右侧：日报内容，卡片式布局，图片缩略图，引用链接可点击跳转
- 经济学习区蓝色高亮，深度洞察紫色卡片

## 使用方式

### 1. Claude Code Skill — `/feed`

封装为 Claude Code Skill，支持以下子命令：

| 命令 | 作用 |
|------|------|
| `/feed` | 生成今日日报（完整流程） |
| `/feed add <URL>` | 添加新信息源 |
| `/feed explore` | 只做主动发现，不生成日报 |
| `/feed sources` | 查看当前所有信息源状态 |
| `/feed profile` | 查看/编辑用户画像 |

### 2. 定时自动运行

通过系统 cron 或 Claude Code CronCreate 设置定时任务：

```bash
# 系统 cron — 每天早上 8:30
30 8 * * * claude -r "run ohmyfeed daily digest"

# 或 Claude Code 内置定时
# CronCreate: "33 8 * * *" → "run ohmyfeed daily digest"
```

流程：cron 触发 → Python 抓取 → Claude 分析 → 输出日报 → git commit 归档。

### 3. 对话式探索

在 Claude Code 中直接对话：

- "帮我看看 Hacker News 今天有什么热帖"
- "这篇关于 Agent 的文章展开讲讲"
- "把今天看到的这些整理成日报吧"

Claude 用 Playwright 实时浏览网页，交互式地探索和分析。

## 项目文件结构

```
ohmyfeed/
├── feeds.yaml                  # 信息源配置
├── profiles/                   # 用户画像
│   ├── identity.md
│   ├── domains/
│   │   ├── ai-tech.md
│   │   ├── product.md
│   │   └── economics.md
│   └── preferences.md
├── src/                        # Python 抓取引擎
│   ├── fetcher/
│   │   ├── rss.py              # RSS 解析
│   │   ├── browser.py          # Playwright 浏览器控制
│   │   ├── screenshot.py       # 截图功能
│   │   └── discovery.py        # 源类型探测 + 外链发现
│   ├── parser/
│   │   ├── extractor.py        # 正文提取
│   │   └── image.py            # 图片筛选与下载
│   └── cli.py                  # CLI 入口
├── prompts/                    # Claude 分析 prompt 模板
│   ├── digest.md               # 日报生成
│   ├── insight.md              # 深度洞察
│   └── discover.md             # 主动发现
├── data/                       # 中间数据
│   └── raw/
│       └── YYYY-MM-DD/
│           ├── items.json
│           └── metadata.json
├── output/                     # 最终输出
│   ├── index.html              # 静态站点入口
│   ├── YYYY-MM-DD.md
│   ├── YYYY-MM-DD.html
│   └── assets/
│       └── YYYY-MM-DD/
│           └── *.png
├── skill/                      # Claude Code Skill 定义
│   └── feed.md
├── pyproject.toml
└── README.md
```

## Skill 执行流程

`/feed` 命令的完整执行流程：

1. **读取配置** — 加载 `feeds.yaml`（信息源）和 `profiles/`（用户画像）
2. **Python 抓取** — 执行 `python -m ohmyfeed fetch`
   - 探测每个 URL 的类型
   - RSS 源 → feedparser 拉取
   - 网页/社交 → Playwright 无头浏览器打开、滚动、抓取
   - 下载关键图片 + 截图存档
   - 跟进有价值外链（1 层深度）
   - 输出 `data/raw/日期/items.json`
3. **Claude 分析** — Claude Code 读取 JSON + 画像文件
   - 按画像筛选和排序
   - 生成逐篇摘要 + 跨源洞察 + 新源推荐
4. **输出生成** — 写入 Markdown 日报 + HTML 页面 + 更新 index.html
5. **归档** — git add + commit
6. **终端预览** — 输出精简摘要到终端

## 约束与边界

- **抓取频率** — 默认每天一次，避免对目标网站造成压力
- **外链深度** — 固定为 1 层，防止无限递归
- **图片筛选** — Claude 判断信息价值，只保存有意义的图片
- **社交媒体** — 依赖 Playwright 模拟浏览，可能受平台反爬限制，需要逐个适配
- **Token 消耗** — 大量源时 Claude 分析的 token 消耗较高，可通过 JSON 中间层裁剪控制
