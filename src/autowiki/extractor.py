"""HTML content extraction for autowiki."""

from __future__ import annotations

import re
from urllib.parse import urlparse, urljoin

import trafilatura


def extract_text(html: str, url: str = "", inner_text: str = "") -> str:
    """Extract clean text from HTML with fallback chain.

    Tries in order:
    1. trafilatura (best quality, handles articles well)
    2. readability-lxml (good for JS-rendered pages with article structure)
    3. inner_text from Playwright (raw visible text, noisy but complete)
    """
    if not html.strip():
        return inner_text or ""

    # Try trafilatura first
    result = trafilatura.extract(html, url=url, include_links=False, include_images=False)
    if result and len(result.strip()) > 100:
        return result

    # Fallback to readability
    try:
        from readability import Document
        doc = Document(html, url=url)
        summary_html = doc.summary()
        # Extract text from readability's cleaned HTML
        readable = trafilatura.extract(summary_html, include_links=False, include_images=False)
        if readable and len(readable.strip()) > 100:
            return readable
    except Exception:
        pass

    # Last resort: raw innerText from Playwright
    if inner_text and len(inner_text.strip()) > 50:
        return inner_text.strip()

    return result or inner_text or ""


def extract_outlinks(html: str, base_url: str = "") -> list[str]:
    """Extract external links from HTML."""
    parsed_base = urlparse(base_url)
    base_domain = parsed_base.hostname or ""

    hrefs = re.findall(r'href=["\']([^"\']+)["\']', html)
    external = []

    for href in hrefs:
        # Resolve relative URLs
        full_url = urljoin(base_url, href) if base_url else href

        parsed = urlparse(full_url)
        if not parsed.scheme or parsed.scheme not in ("http", "https"):
            continue
        # Skip same-domain links
        if parsed.hostname == base_domain:
            continue
        external.append(full_url)

    return list(dict.fromkeys(external))  # deduplicate, preserve order


def extract_image_urls(html: str, base_url: str = "") -> list[str]:
    """Extract image URLs from HTML."""
    srcs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', html)
    urls = []
    for src in srcs:
        full = urljoin(base_url, src) if base_url else src
        if urlparse(full).scheme in ("http", "https"):
            urls.append(full)
    return list(dict.fromkeys(urls))
