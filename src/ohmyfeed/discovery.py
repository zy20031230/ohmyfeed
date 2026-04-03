"""URL type detection for ohmyfeed."""

from __future__ import annotations

from urllib.parse import urlparse

from ohmyfeed.models import SourceType

SOCIAL_DOMAINS = {
    "twitter.com",
    "x.com",
    "mobile.twitter.com",
    "reddit.com",
    "www.reddit.com",
    "old.reddit.com",
    "weibo.com",
    "www.weibo.com",
    "m.weibo.com",
}

RSS_PATH_HINTS = {"/feed", "/rss", "/atom.xml", "/feed.xml", "/rss.xml", "/index.xml"}


def detect_source_type(url: str) -> SourceType:
    """Detect whether a URL is RSS, social media, or generic web."""
    parsed = urlparse(url)
    domain = parsed.hostname or ""

    # Check social media domains
    if domain in SOCIAL_DOMAINS:
        return SourceType.SOCIAL

    # Check known RSS path patterns
    path_lower = parsed.path.lower().rstrip("/")
    if path_lower in RSS_PATH_HINTS or path_lower.endswith((".rss", ".atom", ".xml")):
        return SourceType.RSS

    return SourceType.WEB
