---
name: feed
description: "Personal intelligent feed aggregation — fetch, summarize, and browse your information sources"
---

# /feed — ohmyfeed Daily Digest

You are running the ohmyfeed system. This project lives at the current working directory.

## Available Commands

Based on the user's input, execute the appropriate action:

### `/feed` (no args) — Generate today's daily digest

1. Run the fetch pipeline:
   ```bash
   uv run ohmyfeed fetch
   ```

2. Read the fetched data from `data/raw/YYYY-MM-DD/items.json`

3. Read the user profile from `profiles/` directory (all .md files)

4. Read the prompt template from `prompts/digest.md`

5. Generate the Markdown digest following the template structure:
   - 🔴 重点关注 (2-5 high-priority items)
   - 📰 今日摘要 (all items grouped by category)
   - 🔗 值得跟进的外链
   - 💡 深度洞察
   - 🆕 新源推荐
   - 📎 引用源

6. Write the digest to `output/YYYY-MM-DD.md`

7. Generate HTML:
   ```bash
   uv run python -c "
   from pathlib import Path
   from ohmyfeed.html_generator import generate_day_page, generate_index
   output_dir = Path('output')
   templates_dir = Path('templates')
   generate_day_page(output_dir / 'YYYY-MM-DD.md', output_dir, templates_dir)
   generate_index(output_dir, templates_dir)
   print('HTML generated')
   "
   ```

8. Commit the output:
   ```bash
   git add output/
   git commit -m "digest: YYYY-MM-DD daily feed"
   ```

9. Print a brief terminal summary of the top items.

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

## Important Notes

- Always use `uv run` to execute Python commands
- The fetch step uses Playwright headless browser — it needs chromium installed (`uv run playwright install chromium`)
- For the daily digest generation, YOU (Claude) are the AI analysis engine — read the JSON data and generate the digest directly
- Replace YYYY-MM-DD with today's actual date
- Images are stored in `output/assets/YYYY-MM-DD/`
