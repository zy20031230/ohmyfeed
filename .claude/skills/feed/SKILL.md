---
name: feed
description: "Personal intelligent feed aggregation — fetch, compile knowledge base, and generate daily digests"
---

# /feed — ohmyfeed Knowledge Base & Daily Digest

You are running the ohmyfeed system. This project lives at the current working directory.
The system has three layers:
- **raw/** — raw fetched content (append-only)
- **kb/** — Obsidian-compatible knowledge base (you maintain this)
- **daily/** — daily digest summaries

## Available Commands

Based on the user's input, execute the appropriate action:

### `/feed` (no args) — Fetch, compile, and generate today's digest

#### Phase 1: Fetch

1. Run the fetch pipeline:
   ```bash
   uv run ohmyfeed fetch
   ```
   This saves raw markdown to `raw/YYYY-MM-DD/` and JSON to `data/raw/YYYY-MM-DD/items.json`.

2. Read the raw data from `raw/YYYY-MM-DD/` (all .md files) AND `data/raw/YYYY-MM-DD/items.json`.

3. Read the user profile from `profiles/` directory (all .md files).

4. Read the interests from `feeds.yaml`.

#### Phase 2: Compile to Knowledge Base

This is the core step — YOU are the compiler. For each source's content:

5. **Filter**: Based on user interests in `feeds.yaml` and `profiles/`, decide which items are worth saving to the knowledge base. For arxiv papers, select ~10 most relevant. For blogs/news, save notable items.

6. **Create item files**: For each selected item, run:
   ```bash
   uv run python -c "
   from ohmyfeed.compiler import ensure_item
   ensure_item(
       slug='SLUG',           # e.g. 'arxiv-2604.02174' or 'interconnects-gemma4'
       kind='KIND',           # 'paper', 'article', or 'news'
       frontmatter=DICT,      # see format below
       body='''BODY'''        # markdown body you write
   )
   "
   ```

   Item frontmatter format:
   ```yaml
   title: "Paper/article title"
   date: YYYY-MM-DD
   source: source-name        # e.g. "papers.cool", "interconnects", "hackernews"
   url: https://...
   tags: [tag1, tag2, tag3]
   topics: ["[[topic-slug]]", "[[topic-slug2]]"]
   ```

   Item body should include:
   - A concise summary (2-3 sentences) in the reader's language preference
   - Key findings / takeaways
   - For papers: authors, abstract, categories
   - A `## Related` section with `[[double-links]]` to related items and topics

7. **Update topic files**: For each topic referenced by new items:
   ```bash
   uv run python -c "
   from ohmyfeed.compiler import update_topic
   update_topic('TOPIC-SLUG', 'Display Name', ['item-slug-1', 'item-slug-2'], 'optional description')
   "
   ```

   Standard topic slugs (create new ones as needed):
   - `ai-safety` — AI Safety, alignment, RLHF
   - `llm` — Large Language Models, training, architecture
   - `agents` — AI Agents, tool use, multi-agent
   - `open-models` — Open source models, weights release
   - `startups` — Startups, products, YC
   - `economics` — Economy, markets, policy

8. **Update source files**: For each source that had new items:
   ```bash
   uv run python -c "
   from ohmyfeed.compiler import update_source
   update_source('SOURCE-SLUG', 'Display Name', 'https://url', ['item-slug-1'], 'note')
   "
   ```

9. **Rebuild index**:
   ```bash
   uv run python -c "
   from ohmyfeed.compiler import rebuild_index
   rebuild_index()
   "
   ```

#### Phase 3: Generate Daily Digest

10. Generate the daily digest as `daily/YYYY-MM-DD.md`. The digest should:
    - Link to kb items using `[[slug]]` or `[[slug|display text]]`
    - Follow this structure:
      - 🔴 重点关注 (2-5 high-priority items)
      - 📰 今日摘要 (all items grouped by category)
      - 🔗 值得跟进的外链
      - 💡 深度洞察
      - 📎 引用源 (linking to `[[source-slug]]`)

11. Commit all changes:
    ```bash
    git add raw/ kb/ daily/
    git commit -m "digest: YYYY-MM-DD daily feed"
    ```

12. Print a brief terminal summary of the top items.

### `/feed add <URL>` — Add a new source

1. Read `feeds.yaml`
2. Add the new source with the URL. Ask the user for a brief note.
3. Write updated `feeds.yaml`
4. Commit the change

### `/feed explore` — Discover new sources

1. Read profiles/ and feeds.yaml
2. Read prompts/discover.md
3. Based on user interests, suggest 3-5 new sources
4. If user approves any, add them to feeds.yaml

### `/feed sources` — List current sources

1. Read `feeds.yaml` and print all sources with their notes

### `/feed profile` — View/edit profile

1. List all files in profiles/
2. Ask user what they want to change
3. Edit the relevant profile file

### `/feed search <query>` — Search the knowledge base

1. Use grep/glob to search across `kb/` for matching content
2. Present results with links to relevant items and topics
3. If the kb is large, read `kb/_index.md` first for an overview

### `/feed lint` — Health check the knowledge base

1. Scan `kb/items/` for orphaned items (no topic links)
2. Scan `kb/topics/` for stale topics (no recent items)
3. Check for broken `[[links]]`
4. Suggest improvements: missing topics, items that should be linked, etc.

## Important Notes

- Always use `uv run` to execute Python commands
- The fetch step uses Playwright headless browser for web/social sources
- Arxiv papers are fetched via papers.cool listing + arxiv API (no Playwright needed)
- YOU (Claude) are the AI engine — you read raw data, decide what's important, write summaries, and maintain the knowledge base
- Replace YYYY-MM-DD with today's actual date
- The entire project root is an Obsidian vault — all `[[links]]` should work in Obsidian
- Use `[[slug]]` for links within kb/, and `[[slug|Display Text]]` when you want a readable label
- Prefer Chinese for summaries and insights; keep technical terms and paper titles in English
- The kb/ directory is YOUR domain — maintain it carefully, the user views it in Obsidian but rarely edits directly
