"""Fetcher subpackage — each module handles one source type."""

from autowiki.fetchers.rss import fetch_rss
from autowiki.fetchers.browser import fetch_page, fetch_page_sync
from autowiki.fetchers.arxiv import fetch_papers_cool
from autowiki.fetchers.follow_builders import fetch_follow_builders

__all__ = ["fetch_rss", "fetch_page", "fetch_page_sync", "fetch_papers_cool", "fetch_follow_builders"]
