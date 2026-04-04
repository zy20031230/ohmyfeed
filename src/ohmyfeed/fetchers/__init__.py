"""Fetcher subpackage — each module handles one source type."""

from ohmyfeed.fetchers.rss import fetch_rss
from ohmyfeed.fetchers.browser import fetch_page, fetch_page_sync
from ohmyfeed.fetchers.arxiv import fetch_papers_cool
from ohmyfeed.fetchers.follow_builders import fetch_follow_builders

__all__ = ["fetch_rss", "fetch_page", "fetch_page_sync", "fetch_papers_cool", "fetch_follow_builders"]
