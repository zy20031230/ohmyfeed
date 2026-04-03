# ohmyfeed

Personal intelligent feed aggregation powered by Claude Code.

给任何 URL，自动抓取、AI 总结、生成每日信息摘要。

## Quick Start

1. Install dependencies:
   ```bash
   uv sync
   uv run playwright install chromium
   ```

2. Configure your sources in `feeds.yaml`

3. Set up your profile in `profiles/`

4. Run:
   ```bash
   # Via Claude Code skill
   /feed

   # Via CLI
   uv run ohmyfeed fetch

   # Browse results
   open output/index.html
   # or
   uv run ohmyfeed serve
   ```

## How It Works

1. **Fetch** — Python + Playwright grabs content from any URL (RSS, web pages, social media)
2. **Analyze** — Claude Code reads fetched data + your profile, generates smart digest
3. **Output** — Markdown daily report + HTML viewer with images and source links

## Project Structure

- `feeds.yaml` — Your information sources (URL + note)
- `profiles/` — Your user profile (Markdown files)
- `prompts/` — Claude analysis prompt templates
- `output/` — Generated digests (Markdown + HTML)
- `src/ohmyfeed/` — Python fetch engine
- `skill/feed.md` — Claude Code skill definition

## Automation

```bash
# Add to system cron for daily auto-digest
30 8 * * * cd /path/to/ohmyfeed && claude -r "run /feed"
```
