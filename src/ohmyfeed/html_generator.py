"""Generate HTML pages from Markdown digests."""

from __future__ import annotations

import re
from pathlib import Path

import markdown
from jinja2 import Template


def generate_day_page(
    md_path: Path, output_dir: Path, templates_dir: Path
) -> Path:
    """Convert a Markdown digest to an HTML page."""
    md_content = md_path.read_text()
    date_str = md_path.stem  # e.g. "2026-04-03"

    # Convert markdown to HTML
    html_body = markdown.markdown(
        md_content,
        extensions=["tables", "fenced_code", "footnotes"],
    )

    # Apply styling classes to sections
    html_body = _apply_section_classes(html_body)

    # Load and render template
    template_text = (templates_dir / "page.html").read_text()
    template = Template(template_text)

    # Extract stats from footer if present
    stats_match = re.search(r"抓取 (\d+) 个源 · 分析 (\d+) 篇", md_content)
    stats = f"抓取 {stats_match.group(1)} 个源 · 分析 {stats_match.group(2)} 篇" if stats_match else ""

    rendered = template.render(date=date_str, content=html_body, stats=stats)

    output_path = output_dir / f"{date_str}.html"
    output_path.write_text(rendered)
    return output_path


def generate_index(output_dir: Path, templates_dir: Path) -> Path:
    """Generate index.html with navigation for all day pages."""
    # Find all day HTML files (YYYY-MM-DD.html pattern)
    day_files = sorted(
        [f for f in output_dir.glob("????-??-??.html")],
        reverse=True,
    )

    # Group by month
    months: dict[str, list[str]] = {}
    for f in day_files:
        date_str = f.stem
        month = date_str[:7]  # "2026-04"
        months.setdefault(month, []).append(date_str)

    # Build navigation HTML
    nav_parts = []
    for month, dates in months.items():
        nav_parts.append(f'<div class="month-group">')
        nav_parts.append(f'<div class="month-label">{month}</div>')
        for d in dates:
            nav_parts.append(
                f'<a class="day-link" href="{d}.html" target="content">'
                f'{d}'
                f'</a>'
            )
        nav_parts.append("</div>")

    navigation = "\n".join(nav_parts)

    # Default main content
    if day_files:
        newest = day_files[0].stem
        main_content = f'<iframe name="content" src="{newest}.html"></iframe>'
    else:
        main_content = '<div class="empty-state">还没有日报，运行 /feed 生成第一份</div>'

    template_text = (templates_dir / "index.html").read_text()
    template = Template(template_text)
    rendered = template.render(navigation=navigation, main_content=main_content)

    index_path = output_dir / "index.html"
    index_path.write_text(rendered)
    return index_path


def _apply_section_classes(html: str) -> str:
    """Add CSS classes to section headings for styling."""
    html = html.replace("<h2>🔴", '<h2 class="section-title red">🔴')
    html = html.replace("<h2>📰", '<h2 class="section-title blue">📰')
    html = html.replace("<h2>💡", '<h2 class="section-title purple">💡')
    html = html.replace("<h2>🆕", '<h2 class="section-title green">🆕')
    html = html.replace("<h2>🔗", '<h2 class="section-title">🔗')
    html = html.replace("<h2>📎", '<h2 class="section-title">📎')
    return html
