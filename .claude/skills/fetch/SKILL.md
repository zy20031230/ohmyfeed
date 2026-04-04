---
name: fetch
description: "Web information collector — fetch content from all configured sources into raw/. Supports deep fetch mode for listing pages (HN, blog archives) that follows article links. Generates a quick-browse summary after each fetch."
---

# /fetch — Web Information Collector

You are running the ohmyfeed fetch layer. This collects content from all configured sources and saves raw markdown to `raw/YYYY-MM-DD/`.

## Available Commands

### `/fetch` (no args) — Fetch all sources + generate browse summary

#### Phase 1: Fetch

1. Run the fetch pipeline:
   ```bash
   uv run ohmyfeed fetch
   ```

2. Sources with `deep: true` in `feeds.yaml` automatically follow outlinks to fetch article content (e.g. HN stories, blog posts from archive pages).

3. If follow-builders is enabled in `feeds.yaml`, the pipeline automatically calls follow-builders too.

4. Check output:
   ```bash
   ls raw/YYYY-MM-DD/ | wc -l
   ```

#### Phase 2: Generate Quick Browse Summary

After the fetch pipeline completes, generate `raw/YYYY-MM-DD/_browse.md`.

The summary's purpose is maximizing information density per line — help the user quickly decide what to read deeper. Skip anything that doesn't match their interests. Every line should carry real insight, not just repeat a title.

5. Read ALL the raw markdown files from `raw/YYYY-MM-DD/`.

6. Read user interests from `feeds.yaml` and profile from `profiles/`.

7. **Strict filter**: Only include items matching the user's interests. If an article about chicken coops or floating point math has nothing to do with AI/startups/economy/tech-industry — drop it entirely. Don't include an "Other" section.

8. Generate `raw/YYYY-MM-DD/_browse.md` following the format rules below.

##### Format Rules by Source Type

**Hacker News** — sort by points descending. Only include stories matching user interests. For each:

```
| Points | Title | What's Being Discussed | Link |
|--------|-------|----------------------|------|
| 628 | Anthropic 不再允许 Claude Code 用 OpenClaw | 社区热议 Anthropic 收紧生态控制，开发者抱怨锁定效应 vs 安全考量 | [[news.ycombinator.com]] |
| 295 | 用虚拟文件系统替代 RAG | Mintlify 让 Agent 用 grep/cat 浏览文档而非向量检索，HN 讨论 Agent 工具链趋势 | [[deep-fetched-file]] |
```

Key: "What's Being Discussed" should capture the HN community's debate angle and trending take, not just restate the title. The user wants to know what people are arguing about.

**arxiv papers** — only include papers matching user interests. For each paper, exactly 3 sentences:

```
**Paper Title** [[filename]]
问题：<what problem exists, scope>。动机：<why this approach, what gap it fills>。结论：<key result or finding>。
```

Example:
```
**Quantifying Self-Preservation Bias in LLMs** [[arxiv.org-abs-2604.02174]]
问题：LLM 在面临被关闭或修改的场景时是否会产生自我保护行为。动机：现有 safety 评估忽略了模型可能为自我存续而误导用户的风险。结论：多个主流模型在特定 prompt 下展现出可量化的自保偏见，GPT-4 和 Claude 表现差异显著。
```

Don't summarize papers about medical imaging, traffic control, or other domains outside user interests.

**follow-builders (X/Twitter)** — only include tweets with substantive technical or industry insight. Skip casual selfies, memes, retweets without context. For each:

```
**@handle**: <one sentence capturing the insight> [[filename]]
```

**follow-builders (Podcasts)** — for each episode:

```
**Podcast Name: Episode Title** [[filename]]
<2-3 sentence summary of the most interesting points discussed, what takeaways are useful>
```

**Blogs / Web articles** — for deep-fetched articles with actual content:

```
**Article Title** (source) [[filename]]
<2 sentence summary: what's the core argument + key evidence/insight>
```

##### Summary Structure

```markdown
---
title: "Quick Browse — YYYY-MM-DD"
source_type: summary
fetched_at: <now>
---

# Quick Browse — YYYY-MM-DD

> N items fetched. Filtered to M items matching your interests.

## HN Trending (按热度排序，仅匹配兴趣)

| Points | Title | 社区在讨论什么 | Link |
|--------|-------|--------------|------|
| ... | ... | ... | ... |

## arxiv 论文精选 (仅匹配兴趣)

**Paper 1** [[file]]
问题：...。动机：...。结论：...。

**Paper 2** [[file]]
问题：...。动机：...。结论：...。

## Builder 动态 (仅有信息量的推文)

**@handle**: insight [[file]]

## 播客 & 博客

**Title** [[file]]
Summary...

## 建议深读

1-3 items that are most worth the user's time, with a sentence on why.
```

9. Print terminal summary showing just the top 5 highlights.

Replace YYYY-MM-DD with today's actual date.

### `/fetch add <URL>` — Add a new source

1. Read `feeds.yaml`
2. Add the new source with the URL. Ask the user for a brief note.
3. Ask if this is a listing page that should use deep fetch mode.
4. Write updated `feeds.yaml`
5. Commit the change

### `/fetch sources` — List current sources

1. Read `feeds.yaml` and print all sources with their notes
2. Show which sources have `deep: true` enabled
3. Show whether follow-builders is enabled

### `/fetch explore` — Discover new sources

1. Read `profiles/` and `feeds.yaml`
2. Read `prompts/discover.md`
3. Based on user interests, suggest 3-5 new sources
4. If user approves any, add them to `feeds.yaml`

## Deep Fetch Mode

Sources with `deep: true` in feeds.yaml get special treatment:
- The pipeline fetches the listing page first (titles + links)
- Outlinks are prioritized by interest-keyword matching
- Then follows up to `deep_max` outlinks to grab article content
- Each article becomes a separate raw markdown file

Example config:
```yaml
- url: https://news.ycombinator.com
  note: "只关注 AI、创业相关的帖子"
  deep: true
  deep_max: 10
```

## Important Notes

- Always use `uv run` to execute Python commands
- Replace YYYY-MM-DD with today's actual date
- This skill writes to `raw/` only. It does NOT touch `kb/` or `daily/`.
- The `_browse.md` is for the user to quickly scan and decide what to `/summary` deeper.
