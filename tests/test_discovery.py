from autowiki.discovery import detect_source_type
from autowiki.models import SourceType


def test_detect_twitter():
    assert detect_source_type("https://twitter.com/karpathy") == SourceType.SOCIAL
    assert detect_source_type("https://x.com/karpathy") == SourceType.SOCIAL


def test_detect_reddit():
    assert detect_source_type("https://www.reddit.com/r/MachineLearning") == SourceType.SOCIAL


def test_detect_weibo():
    assert detect_source_type("https://weibo.com/someone") == SourceType.SOCIAL


def test_detect_generic_web():
    assert detect_source_type("https://paulgraham.com") == SourceType.WEB
    assert detect_source_type("https://openai.com/blog") == SourceType.WEB


def test_detect_known_rss_url():
    assert detect_source_type("https://example.com/feed") == SourceType.RSS
    assert detect_source_type("https://example.com/rss") == SourceType.RSS
    assert detect_source_type("https://example.com/atom.xml") == SourceType.RSS
