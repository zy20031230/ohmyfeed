---
name: watch
description: "Quick-add a URL to ohmyfeed's watch list with smart focus suggestions. Use when the user shares a URL and says things like 'follow this', 'watch this', 'track this', 'add this source', or simply pastes a URL asking to monitor it. Also triggers when the user says /watch."
---

# /watch — Smart Source Watcher

Add a URL to ohmyfeed's fetch list with intelligent focus-point suggestions.

## When the user gives you a URL (with or without notes)

### Step 1: Analyze the URL

Fetch the page content to understand what the source is about:

```bash
curl -sL --max-time 15 "<URL>" | head -c 50000 | uv run python -c "
import sys
import trafilatura
html = sys.stdin.read()
text = trafilatura.extract(html, include_links=False) or ''
print(text[:3000])
"
```

If curl fails or returns little content (e.g. JS-heavy SPA), try with Playwright:

```bash
uv run python -c "
from ohmyfeed.fetchers.browser import fetch_page_sync
from ohmyfeed.models import FeedSource, SourceType
items = fetch_page_sync(FeedSource(url='<URL>'), SourceType.WEB)
if items:
    print(items[0].content[:3000])
else:
    print('Could not fetch content')
"
```

### Step 2: Read user context

Read `profiles/` and `feeds.yaml` (interests section) to understand what the user cares about.

### Step 3: Suggest focus points

Based on the page content + user profile, suggest 2-4 specific focus points. Present them as a brief recommendation:

```
📡 Source: interconnects.ai — Nathan Lambert's AI research blog

Suggested focus:
1. RLHF and alignment techniques (matches your AI Safety interest)
2. Open model releases and benchmarks
3. Industry commentary on frontier model labs

Want to adjust these, or add it as-is?
```

If the user already provided notes (e.g. "/watch https://x.com/foo 只关注 AI 相关"), incorporate their notes and augment — don't replace.

### Step 4: Add to feeds.yaml

Once the user confirms (or says "ok" / "好" / "加上" / just moves on):

1. Read current `feeds.yaml`
2. Append the new source under `sources:`:
   ```yaml
   - url: <URL>
     note: "<compiled focus points in one concise sentence>"
   ```
3. Write updated `feeds.yaml`
4. Commit:
   ```bash
   git add feeds.yaml
   git commit -m "watch: add <domain>"
   ```
5. Confirm: "Added ✓ — will be included in next `/fetch`."

## Note format

The `note` field in feeds.yaml serves as the instruction for the fetch + compile pipeline. Write it as a concise directive that tells the AI what to pay attention to when processing this source. Examples from existing sources:

- `"只关注 AI、创业相关的帖子"` — filter instruction
- `"每天从 cs.AI 最新论文中挑选 10 篇最符合用户兴趣的内容"` — selection instruction
- `"Nathan Lambert 的 AI/RLHF/模型对齐博客，每次出现时汇报所有新文章"` — identity + coverage instruction

Match the style: Chinese for general instructions, English terms for technical concepts.

## Edge cases

- **Social media profiles** (x.com, weibo): note should describe what topics to track from this person
- **Subreddits / HN**: note should describe which posts to filter for
- **Arxiv listings**: note should describe selection criteria
- **Personal blogs**: note should describe what's interesting about this author
- **If URL is already in feeds.yaml**: tell the user and offer to update the note instead
