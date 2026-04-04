"""Tests for follow-builders fetcher — JSON parsing and markdown conversion."""

import json
from datetime import datetime, timezone

from ohmyfeed.fetchers.follow_builders import (
    parse_follow_builders_json,
    _tweet_to_item,
    _podcast_to_item,
    _blog_to_item,
)
from ohmyfeed.models import SourceType


SAMPLE_OUTPUT = {
    "status": "ok",
    "generatedAt": "2026-04-04T06:00:00.000Z",
    "x": [
        {
            "source": "x",
            "name": "Andrej Karpathy",
            "handle": "karpathy",
            "bio": "AI researcher",
            "tweets": [
                {
                    "id": "123456",
                    "text": "Building LLM knowledge bases is underrated.",
                    "createdAt": "2026-04-04T01:00:00.000Z",
                    "url": "https://x.com/karpathy/status/123456",
                    "likes": 500,
                    "retweets": 100,
                    "replies": 30,
                    "isQuote": False,
                    "quotedTweetId": None,
                }
            ],
        }
    ],
    "podcasts": [
        {
            "source": "podcast",
            "name": "Latent Space",
            "title": "Episode about AI agents",
            "guid": "ep-001",
            "url": "https://www.youtube.com/@LatentSpacePod",
            "publishedAt": "2026-04-03T16:00:00.000Z",
            "transcript": "Speaker 1: Let me tell you about agents...",
        }
    ],
    "blogs": [
        {
            "source": "blog",
            "name": "Anthropic Engineering",
            "title": "How Claude thinks",
            "url": "https://www.anthropic.com/engineering/how-claude-thinks",
            "publishedAt": "2026-04-02T12:00:00.000Z",
            "content": "Claude uses a chain of thought approach...",
        }
    ],
    "stats": {
        "podcastEpisodes": 1,
        "xBuilders": 1,
        "totalTweets": 1,
        "blogPosts": 1,
    },
}


def test_parse_returns_all_items():
    items = parse_follow_builders_json(SAMPLE_OUTPUT)
    assert len(items) == 3  # 1 tweet + 1 podcast + 1 blog


def test_tweet_to_item():
    builder = SAMPLE_OUTPUT["x"][0]
    tweet = builder["tweets"][0]
    item = _tweet_to_item(builder, tweet)
    assert item.source_type == SourceType.FOLLOW_BUILDERS
    assert item.url == "https://x.com/karpathy/status/123456"
    assert "Karpathy" in item.title
    assert "knowledge bases" in item.content
    assert item.source_url == "https://x.com/karpathy"


def test_podcast_to_item():
    podcast = SAMPLE_OUTPUT["podcasts"][0]
    item = _podcast_to_item(podcast)
    assert item.source_type == SourceType.FOLLOW_BUILDERS
    assert "Latent Space" in item.title
    assert "agents" in item.content
    assert item.url == "https://www.youtube.com/@LatentSpacePod"


def test_blog_to_item():
    blog = SAMPLE_OUTPUT["blogs"][0]
    item = _blog_to_item(blog)
    assert item.source_type == SourceType.FOLLOW_BUILDERS
    assert "How Claude thinks" in item.title
    assert "chain of thought" in item.content
    assert item.url == "https://www.anthropic.com/engineering/how-claude-thinks"


def test_parse_handles_empty_feeds():
    empty = {"status": "ok", "x": [], "podcasts": [], "blogs": [], "stats": {}}
    items = parse_follow_builders_json(empty)
    assert items == []


def test_parse_handles_missing_keys():
    partial = {"status": "ok", "x": [], "stats": {}}
    items = parse_follow_builders_json(partial)
    assert items == []
