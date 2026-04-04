"""Data models for ohmyfeed."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse


class SourceType(Enum):
    RSS = "rss"
    SOCIAL = "social"
    WEB = "web"
    ARXIV = "arxiv"
    FOLLOW_BUILDERS = "follow-builders"
    CLIPPED = "clipped"


@dataclass
class FeedSource:
    url: str
    note: str = ""
    deep: bool = False
    deep_max: int = 10

    @classmethod
    def from_dict(cls, data: dict) -> FeedSource:
        return cls(
            url=data["url"],
            note=data.get("note", ""),
            deep=data.get("deep", False),
            deep_max=data.get("deep_max", 10),
        )


@dataclass
class FetchedItem:
    url: str
    title: str
    source_url: str
    source_note: str
    content: str
    source_type: SourceType
    fetched_at: datetime
    images: list[str] = field(default_factory=list)
    screenshot: Optional[str] = None
    outlinks: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "title": self.title,
            "source_url": self.source_url,
            "source_note": self.source_note,
            "content": self.content,
            "source_type": self.source_type.value,
            "fetched_at": self.fetched_at.isoformat(),
            "images": self.images,
            "screenshot": self.screenshot,
            "outlinks": self.outlinks,
        }

    @classmethod
    def from_dict(cls, data: dict) -> FetchedItem:
        return cls(
            url=data["url"],
            title=data["title"],
            source_url=data["source_url"],
            source_note=data["source_note"],
            content=data["content"],
            source_type=SourceType(data["source_type"]),
            fetched_at=datetime.fromisoformat(data["fetched_at"]),
            images=data.get("images", []),
            screenshot=data.get("screenshot"),
            outlinks=data.get("outlinks", []),
        )

    @property
    def source_slug(self) -> str:
        """Generate a filesystem-safe slug from source URL."""
        parsed = urlparse(self.source_url)
        domain = (parsed.hostname or "unknown").removeprefix("www.")
        path = parsed.path.strip("/").replace("/", "-")
        slug = f"{domain}" + (f"-{path}" if path else "")
        return re.sub(r"[^a-zA-Z0-9._-]", "-", slug)

    @property
    def item_slug(self) -> str:
        """Generate a filesystem-safe slug from the item's own URL."""
        parsed = urlparse(self.url)
        domain = (parsed.hostname or "unknown").removeprefix("www.")
        path = parsed.path.strip("/").replace("/", "-")
        slug = f"{domain}" + (f"-{path}" if path else "")
        return re.sub(r"[^a-zA-Z0-9._-]", "-", slug)

    def to_markdown(self) -> str:
        """Serialize this item as a Markdown file with YAML frontmatter."""
        lines = [
            "---",
            f"title: \"{self.title}\"",
            f"url: {self.url}",
            f"source_url: {self.source_url}",
            f"source_type: {self.source_type.value}",
            f"fetched_at: {self.fetched_at.isoformat()}",
        ]
        if self.source_note:
            lines.append(f"note: \"{self.source_note}\"")
        if self.images:
            lines.append(f"images: {json.dumps(self.images)}")
        if self.screenshot:
            lines.append(f"screenshot: {self.screenshot}")
        lines.append("---")
        lines.append("")
        lines.append(f"# {self.title}")
        lines.append("")
        if self.content:
            lines.append(self.content)
            lines.append("")
        if self.outlinks:
            lines.append("## Outlinks")
            lines.append("")
            for link in self.outlinks:
                lines.append(f"- {link}")
            lines.append("")
        return "\n".join(lines)


@dataclass
class FetchResult:
    date: str
    items: list[FetchedItem] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "items": [item.to_dict() for item in self.items],
        }

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2))

    @classmethod
    def load_json(cls, path: Path) -> FetchResult:
        data = json.loads(path.read_text())
        return cls(
            date=data["date"],
            items=[FetchedItem.from_dict(item) for item in data["items"]],
        )
