from autowiki.models import FeedSource, FetchedItem, FetchResult, SourceType
from datetime import datetime, timezone


def test_feed_source_from_dict():
    data = {"url": "https://example.com", "note": "test source"}
    source = FeedSource.from_dict(data)
    assert source.url == "https://example.com"
    assert source.note == "test source"


def test_feed_source_from_dict_no_note():
    data = {"url": "https://example.com"}
    source = FeedSource.from_dict(data)
    assert source.note == ""


def test_fetched_item_to_dict():
    item = FetchedItem(
        url="https://example.com/post",
        title="Test Post",
        source_url="https://example.com",
        source_note="test",
        content="Some content here",
        source_type=SourceType.WEB,
        fetched_at=datetime(2026, 4, 3, tzinfo=timezone.utc),
    )
    d = item.to_dict()
    assert d["url"] == "https://example.com/post"
    assert d["title"] == "Test Post"
    assert d["source_type"] == "web"
    assert d["content"] == "Some content here"
    assert "fetched_at" in d


def test_fetched_item_from_dict_roundtrip():
    item = FetchedItem(
        url="https://example.com/post",
        title="Test",
        source_url="https://example.com",
        source_note="note",
        content="body",
        source_type=SourceType.RSS,
        fetched_at=datetime(2026, 4, 3, tzinfo=timezone.utc),
    )
    d = item.to_dict()
    restored = FetchedItem.from_dict(d)
    assert restored.url == item.url
    assert restored.source_type == SourceType.RSS


def test_fetch_result_to_json(tmp_path):
    result = FetchResult(
        date="2026-04-03",
        items=[
            FetchedItem(
                url="https://example.com/1",
                title="Post 1",
                source_url="https://example.com",
                source_note="",
                content="content",
                source_type=SourceType.WEB,
                fetched_at=datetime(2026, 4, 3, tzinfo=timezone.utc),
            )
        ],
    )
    path = tmp_path / "items.json"
    result.save_json(path)
    assert path.exists()

    loaded = FetchResult.load_json(path)
    assert len(loaded.items) == 1
    assert loaded.items[0].title == "Post 1"
    assert loaded.date == "2026-04-03"


def test_source_type_follow_builders():
    assert SourceType.FOLLOW_BUILDERS.value == "follow-builders"


def test_source_type_clipped():
    assert SourceType.CLIPPED.value == "clipped"


def test_fetched_item_follow_builders_roundtrip():
    item = FetchedItem(
        url="https://x.com/karpathy/status/123",
        title="Karpathy tweet",
        source_url="https://x.com/karpathy",
        source_note="AI builder",
        content="Some tweet content",
        source_type=SourceType.FOLLOW_BUILDERS,
        fetched_at=datetime(2026, 4, 4, tzinfo=timezone.utc),
    )
    d = item.to_dict()
    assert d["source_type"] == "follow-builders"
    restored = FetchedItem.from_dict(d)
    assert restored.source_type == SourceType.FOLLOW_BUILDERS
