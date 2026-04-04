"""Knowledge base subpackage — compile raw content into Obsidian wiki."""

from ohmyfeed.kb.compiler import (
    ensure_item,
    update_topic,
    update_source,
    rebuild_index,
)

__all__ = ["ensure_item", "update_topic", "update_source", "rebuild_index"]
