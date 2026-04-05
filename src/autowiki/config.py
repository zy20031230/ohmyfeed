"""Configuration loading for autowiki."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from autowiki.models import FeedSource


@dataclass
class FeedsConfig:
    sources: list[FeedSource] = field(default_factory=list)
    interests: list[str] = field(default_factory=list)
    follow_builders_enabled: bool = False


@dataclass
class DomainProfile:
    domain: str
    level: str
    content: str

    def __getitem__(self, key: str):
        return {"domain": self.domain, "level": self.level, "content": self.content}[key]


@dataclass
class UserProfile:
    identity: str = ""
    domains: list[dict] = field(default_factory=list)
    preferences: str = ""

    def to_prompt_context(self) -> str:
        """Serialize profile to text for prompt injection."""
        parts = []
        if self.identity:
            parts.append(f"## 用户身份\n{self.identity}")
        for d in self.domains:
            parts.append(f"## 领域: {d['domain']} (level: {d['level']})\n{d.get('content', '')}")
        if self.preferences:
            parts.append(f"## 阅读偏好\n{self.preferences}")
        return "\n\n".join(parts)


def load_feeds_config(path: Path) -> FeedsConfig:
    """Load feeds.yaml and return FeedsConfig."""
    raw = yaml.safe_load(path.read_text())
    sources = [FeedSource.from_dict(s) for s in raw.get("sources", [])]
    interests = raw.get("interests", []) or []
    fb = raw.get("follow_builders", {}) or {}
    fb_enabled = fb.get("enabled", False)
    return FeedsConfig(sources=sources, interests=interests, follow_builders_enabled=fb_enabled)


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    """Parse YAML frontmatter from markdown. Returns (metadata, body)."""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    meta = yaml.safe_load(parts[1]) or {}
    body = parts[2].strip()
    return meta, body


def load_profiles(profiles_dir: Path) -> UserProfile:
    """Load user profile from profiles/ directory."""
    profile = UserProfile()

    identity_file = profiles_dir / "identity.md"
    if identity_file.exists():
        meta, body = _parse_frontmatter(identity_file.read_text())
        profile.identity = body

    prefs_file = profiles_dir / "preferences.md"
    if prefs_file.exists():
        _, body = _parse_frontmatter(prefs_file.read_text())
        profile.preferences = body

    domains_dir = profiles_dir / "domains"
    if domains_dir.exists():
        for md_file in sorted(domains_dir.glob("*.md")):
            meta, body = _parse_frontmatter(md_file.read_text())
            profile.domains.append({
                "domain": meta.get("domain", md_file.stem),
                "level": meta.get("level", "beginner"),
                "content": body,
            })

    return profile
