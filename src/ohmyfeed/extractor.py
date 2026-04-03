"""HTML content extraction for ohmyfeed."""

from __future__ import annotations

import re
from urllib.parse import urlparse, urljoin

import trafilatura


def extract_text(html: str, url: str = "") -> str:
    """Extract clean text from HTML using trafilatura."""
    if not html.strip():
        return ""
    result = trafilatura.extract(html, url=url, include_links=False, include_images=False)
    return result or ""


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
