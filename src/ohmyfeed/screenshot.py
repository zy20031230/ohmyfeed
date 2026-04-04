"""Screenshot and image download utilities."""

from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import Page


async def take_screenshot(page: Page, assets_dir: Path, url: str) -> str:
    """Take a full-page screenshot, return relative path."""
    assets_dir.mkdir(parents=True, exist_ok=True)
    slug = _url_to_slug(url)
    filename = f"{slug}-screenshot.png"
    filepath = assets_dir / filename
    await page.screenshot(path=str(filepath), full_page=False, timeout=10000)
    return filename


async def download_images(
    page: Page, image_urls: list[str], assets_dir: Path
) -> list[str]:
    """Download images via Playwright, return list of saved filenames."""
    assets_dir.mkdir(parents=True, exist_ok=True)
    saved = []

    for img_url in image_urls:
        try:
            response = await page.request.get(img_url, timeout=10000)
            if response.ok:
                body = await response.body()
                # Skip tiny images (likely icons/spacers)
                if len(body) < 5000:
                    continue
                ext = _guess_extension(img_url, response.headers.get("content-type", ""))
                slug = _url_to_slug(img_url)
                filename = f"{slug}{ext}"
                (assets_dir / filename).write_bytes(body)
                saved.append(filename)
        except Exception:
            continue

    return saved


def _url_to_slug(url: str) -> str:
    """Convert URL to a filesystem-safe slug."""
    h = hashlib.md5(url.encode()).hexdigest()[:8]
    parsed = urlparse(url)
    path_part = parsed.path.strip("/").replace("/", "-")[:40]
    return f"{path_part}-{h}" if path_part else h


def _guess_extension(url: str, content_type: str) -> str:
    """Guess image file extension."""
    if "png" in content_type or url.endswith(".png"):
        return ".png"
    if "gif" in content_type or url.endswith(".gif"):
        return ".gif"
    if "webp" in content_type or url.endswith(".webp"):
        return ".webp"
    return ".jpg"
