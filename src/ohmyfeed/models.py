"""Data models for ohmyfeed."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Optional


class SourceType(Enum):
    RSS = "rss"
    SOCIAL = "social"
    WEB = "web"


@dataclass
class FeedSource:
    url: str
    note: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> FeedSource:
        return cls(url=data["url"], note=data.get("note", ""))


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
