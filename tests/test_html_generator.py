from pathlib import Path
from ohmyfeed.html_generator import generate_day_page, generate_index


def test_generate_day_page(tmp_path):
    templates_dir = Path(__file__).resolve().parent.parent / "templates"
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    md_content = """# ohmyfeed 日报 — 2026-04-03

## 🔴 重点关注

### Test Article
> 来源：Test Blog

This is a test article summary.

---

*由 ohmyfeed 自动生成 | 抓取 2 个源 · 分析 5 篇内容*
"""
    md_path = output_dir / "2026-04-03.md"
    md_path.write_text(md_content)

    html_path = generate_day_page(md_path, output_dir, templates_dir)
    assert html_path.exists()
    html = html_path.read_text()
    assert "2026-04-03" in html
    assert "Test Article" in html


def test_generate_index(tmp_path):
    templates_dir = Path(__file__).resolve().parent.parent / "templates"
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    # Create a couple of fake day pages
    (output_dir / "2026-04-03.html").write_text("<html>day1</html>")
    (output_dir / "2026-04-02.html").write_text("<html>day2</html>")

    index_path = generate_index(output_dir, templates_dir)
    assert index_path.exists()
    html = index_path.read_text()
    assert "2026-04-03" in html
    assert "2026-04-02" in html
