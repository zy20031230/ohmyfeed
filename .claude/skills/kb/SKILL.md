---
name: kb
description: "Knowledge base manager — compile raw content into Obsidian wiki and generate daily digests"
---

# /kb — Knowledge Base Manager

You are running the ohmyfeed knowledge base layer. This reads raw content from `raw/` and compiles it into the Obsidian-compatible `kb/` wiki, then generates daily digests to `daily/`.

## Available Commands

### `/kb compile` — Compile today's raw content into the knowledge base

#### Phase 1: Scan

1. Read what's available:
   ```bash
   uv run ohmyfeed kb compile --date YYYY-MM-DD
   ```
   This reports how many raw items and clipped items are ready.

2. Read the raw files from `raw/YYYY-MM-DD/` (all .md files).

3. Also check for clipped content:
   ```bash
   uv run ohmyfeed kb ingest
   ```

4. Read the user profile from `profiles/` directory.

5. Read the interests from `feeds.yaml`.

#### Phase 2: Compile to Knowledge Base

This is the core step — YOU are the compiler. For each source's content:

6. **Filter**: Based on user interests in `feeds.yaml` and `profiles/`, decide which items are worth saving. For arxiv papers, select ~10 most relevant. For blogs/news, save notable items. For follow-builders content, pick the most insightful tweets, podcast highlights, and blog posts.

7. **Create item files**: For each selected item, run:
   ```bash
   uv run python -c "
   from ohmyfeed.kb import ensure_item
   ensure_item(
       slug='SLUG',
       kind='KIND',           # 'paper', 'article', or 'news'
       frontmatter=DICT,
       body='''BODY'''
   )
   "
   ```

   Item frontmatter format:
   ```yaml
   title: "Paper/article title"
   date: YYYY-MM-DD
   source: source-name
   url: https://...
   tags: [tag1, tag2, tag3]
   topics: ["[[topic-slug]]", "[[topic-slug2]]"]
   ```

   Item body should include:
   - A concise summary (2-3 sentences) in the reader's language preference
   - Key findings / takeaways
   - For papers: authors, abstract, categories
   - For follow-builders tweets: original text, engagement stats
   - For follow-builders podcasts: key quotes, topics discussed
   - A `## Related` section with `[[double-links]]` to related items and topics

8. **Mark clipped items as ingested**: For items from `raw/clipped/`:
   ```bash
   uv run python -c "
   from ohmyfeed.kb import mark_as_ingested
   from pathlib import Path
   mark_as_ingested(Path('raw/clipped/FILENAME.md'))
   "
   ```

9. **Update topic files**: For each topic referenced by new items:
   ```bash
   uv run python -c "
   from ohmyfeed.kb import update_topic
   update_topic('TOPIC-SLUG', 'Display Name', ['item-slug-1', 'item-slug-2'], 'optional description')
   "
   ```

10. **Update source files**: For each source that had new items:
    ```bash
    uv run python -c "
    from ohmyfeed.kb import update_source
    update_source('SOURCE-SLUG', 'Display Name', 'https://url', ['item-slug-1'], 'note')
    "
    ```

11. **Rebuild index**:
    ```bash
    uv run ohmyfeed kb rebuild-index
    ```

### `/kb digest` — Generate today's daily digest

12. Generate the daily digest as `daily/YYYY-MM-DD.md`. The digest should:
    - Link to kb items using `[[slug]]` or `[[slug|display text]]`
    - Follow this structure:
      - 🔴 重点关注 (2-5 high-priority items)
      - 📰 今日摘要 (all items grouped by category)
      - 🔗 值得跟进的外链
      - 💡 深度洞察
      - 📎 引用源 (linking to `[[source-slug]]`)

13. Commit all changes:
    ```bash
    git add raw/ kb/ daily/
    git commit -m "digest: YYYY-MM-DD daily feed"
    ```

14. Print a brief terminal summary of the top items.

### `/kb ingest` — Process Web Clipper inbox only

1. Scan `raw/clipped/` for un-ingested items:
   ```bash
   uv run ohmyfeed kb ingest
   ```

2. For each un-ingested clip, follow the same compile flow as above (steps 6-11).

### `/kb search <query>` — Search the knowledge base

1. Use grep/glob to search across `kb/` for matching content
2. Present results with links to relevant items and topics
3. If the kb is large, read `kb/_index.md` first for an overview

### `/kb lint` — Health check the knowledge base

1. Scan `kb/items/` for orphaned items (no topic links)
2. Scan `kb/topics/` for stale topics (no recent items)
3. Check for broken `[[links]]`
4. Suggest improvements

## Important Notes

- Always use `uv run` to execute Python commands
- YOU (Claude) are the AI engine — you read raw data, decide what's important, write summaries, and maintain the knowledge base
- Replace YYYY-MM-DD with today's actual date
- The entire project root is an Obsidian vault — all `[[links]]` should work in Obsidian
- Use `[[slug]]` for links within kb/, and `[[slug|Display Text]]` for readable labels
- Prefer Chinese for summaries and insights; keep technical terms and titles in English
- The kb/ directory is YOUR domain — maintain it carefully
- This skill ONLY reads from `raw/` and writes to `kb/` and `daily/`. It does NOT fetch.
