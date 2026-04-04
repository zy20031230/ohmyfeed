"""Playwright-based browser fetcher for web pages and social media."""

from __future__ import annotations

import asyncio
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from playwright.async_api import async_playwright, Page

from ohmyfeed.models import FeedSource, FetchedItem, SourceType
from ohmyfeed.extractor import extract_text, extract_outlinks, extract_image_urls
from ohmyfeed.screenshot import take_screenshot, download_images


def _get_proxy() -> Optional[dict]:
    """Read proxy settings from environment variables.

    Playwright needs username/password extracted from the URL separately,
    unlike curl which handles user:pass@host inline.
    """
    from urllib.parse import urlparse

    proxy_url = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY") \
        or os.environ.get("http_proxy") or os.environ.get("HTTP_PROXY")
    if not proxy_url:
        return None

    parsed = urlparse(proxy_url)
    proxy: dict = {"server": f"{parsed.scheme}://{parsed.hostname}:{parsed.port}"}
    if parsed.username:
        proxy["username"] = parsed.username
    if parsed.password:
        proxy["password"] = parsed.password
    return proxy


async def fetch_page(
    source: FeedSource,
    source_type: SourceType,
    assets_dir: Optional[Path] = None,
) -> list[FetchedItem]:
    """Fetch a web page using Playwright headless browser."""
    proxy = _get_proxy()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy=proxy)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            viewport={"width": 1280, "height": 900},
        )
        page = await context.new_page()

        try:
            await page.goto(source.url, wait_until="networkidle", timeout=30000)
            await _auto_scroll(page)

            html = await page.content()
            title = await page.title()

            # Get innerText as fallback for JS-heavy pages
            inner_text = await page.evaluate("document.body ? document.body.innerText : ''")

            content = extract_text(html, url=source.url, inner_text=inner_text)
            outlinks = extract_outlinks(html, base_url=source.url)
            image_urls = extract_image_urls(html, base_url=source.url)

            # Take screenshot if assets_dir provided (non-fatal on failure)
            screenshot_path = None
            if assets_dir:
                try:
                    screenshot_path = await take_screenshot(page, assets_dir, source.url)
                except Exception as e:
                    print(f"  [warn] Screenshot failed for {source.url}: {e}")

            # Download key images (non-fatal on failure)
            downloaded_images = []
            if assets_dir and image_urls:
                try:
                    downloaded_images = await download_images(
                        page, image_urls[:5], assets_dir  # limit to 5 images
                    )
                except Exception as e:
                    print(f"  [warn] Image download failed: {e}")

            item = FetchedItem(
                url=source.url,
                title=title or source.url,
                source_url=source.url,
                source_note=source.note,
                content=content,
                source_type=source_type,
                fetched_at=datetime.now(timezone.utc),
                images=downloaded_images,
                screenshot=screenshot_path,
                outlinks=outlinks[:20],  # limit outlinks
            )
            return [item]

        except Exception as e:
            print(f"[ohmyfeed] Error fetching {source.url}: {e}")
            return []
        finally:
            await browser.close()


async def _auto_scroll(page: Page, max_scrolls: int = 3) -> None:
    """Scroll down the page to trigger lazy loading."""
    for _ in range(max_scrolls):
        await page.evaluate("window.scrollBy(0, window.innerHeight)")
        await page.wait_for_timeout(800)


def fetch_page_sync(
    source: FeedSource,
    source_type: SourceType,
    assets_dir: Optional[Path] = None,
) -> list[FetchedItem]:
    """Synchronous wrapper for fetch_page."""
    return asyncio.run(fetch_page(source, source_type, assets_dir))
