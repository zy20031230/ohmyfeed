"""Deep fetcher — follows outlinks from listing pages and fetches each article.

For listing-style pages like Hacker News or blog archives, the main page
only contains titles and links. Deep fetch follows those links to grab
the actual article content, producing one FetchedItem per article.
"""

from __future__ import annotations

import asyncio
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from playwright.async_api import async_playwright, Page

from autowiki.models import FeedSource, FetchedItem, SourceType
from autowiki.extractor import extract_text, extract_outlinks, extract_image_urls


def _get_proxy() -> Optional[dict]:
    """Read proxy settings, splitting user:pass for Playwright."""
    from urllib.parse import urlparse as _urlparse

    proxy_url = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY") \
        or os.environ.get("http_proxy") or os.environ.get("HTTP_PROXY")
    if not proxy_url:
        return None
    parsed = _urlparse(proxy_url)
    proxy: dict = {"server": f"{parsed.scheme}://{parsed.hostname}:{parsed.port}"}
    if parsed.username:
        proxy["username"] = parsed.username
    if parsed.password:
        proxy["password"] = parsed.password
    return proxy


# Domains to skip when following outlinks (same-site nav, login pages, etc.)
_SKIP_DOMAINS = {"news.ycombinator.com", "github.com/login", "accounts.google.com"}


def _is_worth_following(url: str, source_url: str) -> bool:
    """Filter outlinks to keep only article-like URLs worth deep-fetching."""
    parsed = urlparse(url)
    source_parsed = urlparse(source_url)

    # Skip same-domain links (e.g. HN comment pages)
    if parsed.hostname == source_parsed.hostname:
        return False

    # Skip common non-article patterns
    if any(skip in url for skip in _SKIP_DOMAINS):
        return False

    # Must be http(s)
    if parsed.scheme not in ("http", "https"):
        return False

    return True


# Keywords extracted from common interest categories for quick matching
_INTEREST_KEYWORDS = {
    "ai", "llm", "gpt", "claude", "anthropic", "openai", "agent", "alignment",
    "safety", "rlhf", "transformer", "model", "neural", "ml", "machine learning",
    "deep learning", "rag", "embedding", "fine-tune", "finetuning", "reasoning",
    "startup", "yc", "y combinator", "founder", "fundraise", "seed", "series",
    "product", "saas", "launch", "pivot", "venture", "vc",
    "economy", "gdp", "inflation", "market", "trade", "tariff", "gold",
    "treasury", "fed", "interest rate", "recession",
}


def _prioritize_by_interest(
    urls: list[str], listing_text: str, note: str
) -> list[str]:
    """Reorder URLs so those near interest-related text come first.

    Strategy: for each URL, find its domain in the listing text and check
    if nearby text (within ~200 chars) contains interest keywords from the
    note or the global keyword set. URLs with matches get priority.
    """
    # Build keyword set from note + global keywords
    note_lower = note.lower()
    keywords = set(_INTEREST_KEYWORDS)
    # Add words from the note itself
    for word in note_lower.replace(",", " ").replace("、", " ").split():
        if len(word) >= 2:
            keywords.add(word)

    text_lower = listing_text.lower()

    scored: list[tuple[int, str]] = []
    for url in urls:
        # Find URL domain in listing text to locate context
        parsed = urlparse(url)
        domain = (parsed.hostname or "").removeprefix("www.")
        # Also try the path for more specific matching
        path_hint = parsed.path.strip("/").split("/")[-1] if parsed.path else ""

        score = 0
        # Search for domain mention in listing text
        pos = text_lower.find(domain)
        if pos == -1 and path_hint:
            pos = text_lower.find(path_hint.lower())

        if pos >= 0:
            # Check surrounding context (200 chars before and after)
            context = text_lower[max(0, pos - 200) : pos + 200]
            for kw in keywords:
                if kw in context:
                    score += 1

        # Also check URL itself for keywords
        url_lower = url.lower()
        for kw in keywords:
            if kw in url_lower:
                score += 2  # URL match is strong signal

        scored.append((score, url))

    # Sort by score descending, preserving original order for ties
    scored.sort(key=lambda x: -x[0])

    prioritized = [url for _, url in scored]
    if prioritized != urls:
        # Log what changed
        top_domains = [urlparse(u).hostname for u in prioritized[:5]]
        print(f"  [deep] Interest-prioritized top 5: {top_domains}")

    return prioritized


async def deep_fetch_page(
    source: FeedSource,
    source_type: SourceType,
    assets_dir: Optional[Path] = None,
) -> list[FetchedItem]:
    """Fetch a listing page, then follow outlinks to get article content.

    Returns one FetchedItem per outlink article (not the listing page itself).
    Also returns the listing page item as the first element for reference.
    """
    proxy = _get_proxy()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy=proxy)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            viewport={"width": 1280, "height": 900},
        )

        try:
            # Step 1: Fetch the listing page to get outlinks
            page = await context.new_page()
            await page.goto(source.url, wait_until="networkidle", timeout=30000)

            # Scroll to load more content
            for _ in range(3):
                await page.evaluate("window.scrollBy(0, window.innerHeight)")
                await page.wait_for_timeout(800)

            html = await page.content()
            listing_title = await page.title()
            inner_text = await page.evaluate(
                "document.body ? document.body.innerText : ''"
            )
            listing_content = extract_text(html, url=source.url, inner_text=inner_text)
            outlinks = extract_outlinks(html, base_url=source.url)
            await page.close()

            # Listing page item (for reference / overview)
            listing_item = FetchedItem(
                url=source.url,
                title=listing_title or source.url,
                source_url=source.url,
                source_note=source.note,
                content=listing_content,
                source_type=source_type,
                fetched_at=datetime.now(timezone.utc),
                outlinks=outlinks[:30],
            )

            # Step 2: Filter and prioritize outlinks
            article_urls = [u for u in outlinks if _is_worth_following(u, source.url)]

            # Prioritize links that appear near interest-related text
            # by matching the listing page content around each link
            article_urls = _prioritize_by_interest(
                article_urls, inner_text, source.note
            )
            article_urls = article_urls[: source.deep_max]

            print(f"  [deep] Found {len(outlinks)} outlinks, following {len(article_urls)} articles (interest-prioritized)")

            # Step 3: Fetch each article
            items = [listing_item]
            for i, url in enumerate(article_urls):
                try:
                    article_page = await context.new_page()
                    await article_page.goto(url, wait_until="networkidle", timeout=20000)

                    art_html = await article_page.content()
                    art_title = await article_page.title()
                    art_inner = await article_page.evaluate(
                        "document.body ? document.body.innerText : ''"
                    )
                    art_content = extract_text(art_html, url=url, inner_text=art_inner)

                    await article_page.close()

                    if art_content and len(art_content.strip()) > 100:
                        item = FetchedItem(
                            url=url,
                            title=art_title or url,
                            source_url=source.url,
                            source_note=f"[deep] via {source.url}: {source.note}",
                            content=art_content,
                            source_type=source_type,
                            fetched_at=datetime.now(timezone.utc),
                        )
                        items.append(item)
                        print(f"  [deep] {i+1}/{len(article_urls)} ✓ {art_title[:60]}")
                    else:
                        print(f"  [deep] {i+1}/{len(article_urls)} ✗ empty: {url[:60]}")

                except Exception as e:
                    print(f"  [deep] {i+1}/{len(article_urls)} ✗ error: {str(e)[:60]}")
                    continue

            return items

        except Exception as e:
            print(f"[autowiki] Error in deep fetch {source.url}: {e}")
            return []
        finally:
            await browser.close()


def deep_fetch_page_sync(
    source: FeedSource,
    source_type: SourceType,
    assets_dir: Optional[Path] = None,
) -> list[FetchedItem]:
    """Synchronous wrapper for deep_fetch_page."""
    return asyncio.run(deep_fetch_page(source, source_type, assets_dir))
