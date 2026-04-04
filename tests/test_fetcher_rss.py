from unittest.mock import patch, MagicMock
from ohmyfeed.fetchers.rss import fetch_rss
from ohmyfeed.models import FeedSource, SourceType


SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Test Blog</title>
    <item>
      <title>First Post</title>
      <link>https://example.com/post-1</link>
      <description>This is the first post content.</description>
      <pubDate>Thu, 03 Apr 2026 00:00:00 GMT</pubDate>
    </item>
    <item>
      <title>Second Post</title>
      <link>https://example.com/post-2</link>
      <description>Second post content.</description>
      <pubDate>Wed, 02 Apr 2026 00:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>"""


def test_fetch_rss_parses_items():
    source = FeedSource(url="https://example.com/feed", note="test blog")
    parsed = feedparser_result(SAMPLE_RSS)
    with patch("ohmyfeed.fetchers.rss.feedparser.parse") as mock_parse:
        mock_parse.return_value = parsed
        items = fetch_rss(source)

    assert len(items) == 2
    assert items[0].title == "First Post"
    assert items[0].url == "https://example.com/post-1"
    assert items[0].source_url == "https://example.com/feed"
    assert items[0].source_note == "test blog"
    assert items[0].source_type == SourceType.RSS
    assert "first post content" in items[0].content.lower()


def test_fetch_rss_empty_feed():
    source = FeedSource(url="https://example.com/feed", note="empty")
    parsed = feedparser_result(
        '<?xml version="1.0"?><rss version="2.0"><channel></channel></rss>'
    )
    with patch("ohmyfeed.fetchers.rss.feedparser.parse") as mock_parse:
        mock_parse.return_value = parsed
        items = fetch_rss(source)
    assert items == []


def feedparser_result(xml_str: str):
    """Helper: parse XML string with real feedparser for realistic mock."""
    import feedparser
    return feedparser.parse(xml_str)
