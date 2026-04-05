from pathlib import Path
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone

from autowiki.fetch_pipeline import run_fetch_pipeline
from autowiki.models import FeedSource, FetchedItem, FetchResult, SourceType
from autowiki.config import FeedsConfig


def _make_item(url: str, title: str, source_type: SourceType) -> FetchedItem:
    return FetchedItem(
        url=url,
        title=title,
        source_url=url,
        source_note="test",
        content="Some content",
        source_type=source_type,
        fetched_at=datetime(2026, 4, 3, tzinfo=timezone.utc),
    )


def test_pipeline_routes_rss_and_web(tmp_path):
    config = FeedsConfig(
        sources=[
            FeedSource(url="https://example.com/feed", note="rss source"),
            FeedSource(url="https://example.com/blog", note="web source"),
        ],
        interests=["AI"],
    )

    with patch("autowiki.fetch_pipeline.detect_source_type") as mock_detect, \
         patch("autowiki.fetch_pipeline.fetch_rss") as mock_rss, \
         patch("autowiki.fetch_pipeline.fetch_page_sync") as mock_browser:

        mock_detect.side_effect = [SourceType.RSS, SourceType.WEB]
        mock_rss.return_value = [_make_item("https://example.com/post1", "RSS Post", SourceType.RSS)]
        mock_browser.return_value = [_make_item("https://example.com/blog", "Web Post", SourceType.WEB)]

        result = run_fetch_pipeline(config, data_dir=tmp_path, date_str="2026-04-03")

    assert isinstance(result, FetchResult)
    assert len(result.items) == 2
    assert result.date == "2026-04-03"
    # Verify JSON was saved
    json_path = tmp_path / "raw" / "2026-04-03" / "items.json"
    assert json_path.exists()


def test_pipeline_handles_fetch_error(tmp_path):
    config = FeedsConfig(
        sources=[FeedSource(url="https://broken.example.com", note="broken")],
        interests=[],
    )

    with patch("autowiki.fetch_pipeline.detect_source_type") as mock_detect, \
         patch("autowiki.fetch_pipeline.fetch_page_sync") as mock_browser:

        mock_detect.return_value = SourceType.WEB
        mock_browser.side_effect = Exception("network error")

        result = run_fetch_pipeline(config, data_dir=tmp_path, date_str="2026-04-03")

    assert isinstance(result, FetchResult)
    assert len(result.items) == 0


def test_pipeline_includes_follow_builders(tmp_path):
    config = FeedsConfig(
        sources=[],
        interests=["AI"],
        follow_builders_enabled=True,
    )

    fb_item = _make_item(
        "https://x.com/karpathy/status/123",
        "Karpathy tweet",
        SourceType.FOLLOW_BUILDERS,
    )

    with patch("autowiki.fetch_pipeline.fetch_follow_builders") as mock_fb:
        mock_fb.return_value = [fb_item]
        result = run_fetch_pipeline(config, data_dir=tmp_path, date_str="2026-04-04")

    assert len(result.items) == 1
    assert result.items[0].source_type == SourceType.FOLLOW_BUILDERS


def test_pipeline_skips_follow_builders_when_disabled(tmp_path):
    config = FeedsConfig(
        sources=[],
        interests=[],
        follow_builders_enabled=False,
    )

    with patch("autowiki.fetch_pipeline.fetch_follow_builders") as mock_fb:
        result = run_fetch_pipeline(config, data_dir=tmp_path, date_str="2026-04-04")

    mock_fb.assert_not_called()
    assert len(result.items) == 0
