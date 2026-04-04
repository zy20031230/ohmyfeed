---
name: summary
description: "Capture discussion and browsing insights into today's raw markdown. Use when the user says 'summarize this', 'save this discussion', 'write this up', 'capture these notes', or after browsing and discussing fetched content. Also use when the user wants to add notes, insights, or commentary to the day's knowledge base."
---

# /summary — Capture Discussion into Raw Markdown

You help the user turn browsing sessions, discussions, and explorations into structured raw markdown files that feed into the ohmyfeed knowledge base.

The core idea: after `/fetch` brings in raw content and the user browses and discusses it with you, this skill captures those insights back into `raw/YYYY-MM-DD/` so they persist and can be compiled into the knowledge base.

## When to Use

- After exploring fetched content together ("这篇文章挺有意思，帮我总结一下")
- After a research discussion ("我们刚才聊的这些观点，记录下来")
- When the user wants to annotate or add commentary to existing content
- When the user reads an article and wants a structured takeaway

## Available Commands

### `/summary` (no args) — Summarize today's discussion

1. Review the current conversation for substantive content:
   - Articles or papers the user read and discussed
   - Insights, opinions, or connections the user made
   - Questions explored and answers found
   - URLs visited and key takeaways

2. Read the user profile from `profiles/` to match their preferred style.

3. Generate `raw/YYYY-MM-DD/discussion-summary.md`:

   ```markdown
   ---
   title: "Discussion Summary — YYYY-MM-DD"
   source_type: clipped
   fetched_at: <now>
   note: "User discussion and browsing session notes"
   ---

   # Discussion Summary — YYYY-MM-DD

   ## Topics Explored

   ### [Topic 1 title]
   - What was discussed
   - Key insight or takeaway
   - Related: [[raw-filename]] (link to the source article if applicable)

   ### [Topic 2 title]
   - ...

   ## Key Insights
   - Cross-cutting observations from the discussion
   - Connections between different items

   ## Open Questions
   - Things to follow up on
   - Unanswered questions that came up

   ## Sources Referenced
   - [[filename]] — brief note
   ```

4. Commit:
   ```bash
   git add raw/YYYY-MM-DD/discussion-summary.md
   git commit -m "summary: YYYY-MM-DD discussion notes"
   ```

### `/summary <topic>` — Summarize a specific article or topic

1. Find the relevant raw markdown file(s) in `raw/YYYY-MM-DD/` matching the topic.

2. Read the full content of those files.

3. Read the user profile to know their interests and preferred depth level.

4. Generate `raw/YYYY-MM-DD/summary-<topic-slug>.md`:

   ```markdown
   ---
   title: "Summary: <Article Title>"
   url: <original-url>
   source_type: clipped
   fetched_at: <now>
   note: "User-requested deep summary"
   ---

   # <Article Title>

   ## TL;DR
   One paragraph executive summary.

   ## Key Points
   - Numbered or bulleted main takeaways
   - Each with enough context to be useful standalone

   ## Why This Matters
   How this connects to the user's interests (reference their profile).

   ## Notable Details
   - Technical details, data points, quotes worth preserving

   ## Related
   - [[other-raw-files]] that connect to this topic
   - External links worth following up
   ```

5. Print the summary in terminal too (not just save to file).

6. Commit:
   ```bash
   git add raw/YYYY-MM-DD/summary-*.md
   git commit -m "summary: <topic-slug>"
   ```

### `/summary add <note>` — Quick note capture

For when the user just wants to jot down a thought without a full summary.

1. Append to `raw/YYYY-MM-DD/notes.md` (create if doesn't exist):

   ```markdown
   ---
   title: "Quick Notes — YYYY-MM-DD"
   source_type: clipped
   fetched_at: <now>
   ---

   # Quick Notes — YYYY-MM-DD
   ```

2. Append the note with timestamp:
   ```markdown
   ## HH:MM — <note>
   ```

3. Don't commit on every note — just save the file. The user can commit when ready.

### `/summary` and kb/ integration

When generating a summary (any subcommand), also consider writing directly to kb/:

1. **If the summary is about a topic already in kb/**: Update the wiki item's body or add a `## User Commentary` section with new insights from the discussion.

2. **If the discussion produced new ideas**: Append to `kb/notes/ideas/_index.md` under `## Open`:
   ```
   - YYYY-MM-DD — <idea title>
     灵感: [[slug]]  Tags: #tag1 #tag2
   ```

3. **If the summary covers a new article/paper not yet in kb/**: Create a new wiki item file directly at `kb/wiki/items/<kind>/<topic>/<slug>.md` with proper frontmatter, and update the relevant indexes.

The summary still writes to `raw/YYYY-MM-DD/` as before (for archival), but now ALSO writes to `kb/` in real-time so knowledge doesn't wait for the next `/kb compile` cycle.

## Writing Style

- Match the user's language preference (Chinese for summaries, English for technical terms)
- Be concise but insightful — don't just repeat the article, add analysis
- Connect dots between different items when possible
- Use `[[wikilinks]]` to reference other raw files in the same date directory
- The summary files use `source_type: clipped` so they get picked up by `/kb compile` like Web Clipper content

## Important Notes

- Replace YYYY-MM-DD with today's actual date
- All summary files go into `raw/YYYY-MM-DD/` alongside fetched content
- These files will be processed by `/kb compile` in the same pipeline as other raw content
- The `source_type: clipped` ensures the kb layer treats them as user-curated content
