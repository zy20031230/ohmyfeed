from pathlib import Path
from autowiki.config import load_feeds_config, load_profiles, FeedsConfig, UserProfile


def test_load_feeds_config(tmp_path):
    config_file = tmp_path / "feeds.yaml"
    config_file.write_text("""
sources:
  - url: https://example.com
    note: "test"
  - url: https://other.com

interests:
  - "AI"
  - "经济"
""")
    config = load_feeds_config(config_file)
    assert isinstance(config, FeedsConfig)
    assert len(config.sources) == 2
    assert config.sources[0].url == "https://example.com"
    assert config.sources[0].note == "test"
    assert config.sources[1].note == ""
    assert config.interests == ["AI", "经济"]


def test_load_feeds_config_empty_interests(tmp_path):
    config_file = tmp_path / "feeds.yaml"
    config_file.write_text("""
sources:
  - url: https://example.com
""")
    config = load_feeds_config(config_file)
    assert config.interests == []


def test_load_profiles(tmp_path):
    profiles_dir = tmp_path / "profiles"
    profiles_dir.mkdir()
    (profiles_dir / "identity.md").write_text("""---
name: Test User
role: developer
---

I am a developer.
""")
    domains_dir = profiles_dir / "domains"
    domains_dir.mkdir()
    (domains_dir / "ai.md").write_text("""---
domain: AI
level: expert
---

I focus on LLMs.
""")
    (profiles_dir / "preferences.md").write_text("""---
type: preferences
---

I like concise content.
""")

    profile = load_profiles(profiles_dir)
    assert isinstance(profile, UserProfile)
    assert profile.identity is not None
    assert "developer" in profile.identity
    assert len(profile.domains) == 1
    assert profile.domains[0]["level"] == "expert"
    assert profile.domains[0]["domain"] == "AI"
    assert "concise" in profile.preferences


def test_load_profiles_empty_dir(tmp_path):
    profiles_dir = tmp_path / "profiles"
    profiles_dir.mkdir()
    profile = load_profiles(profiles_dir)
    assert profile.identity == ""
    assert profile.domains == []
    assert profile.preferences == ""
