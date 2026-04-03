from ohmyfeed.extractor import extract_text, extract_outlinks


SAMPLE_HTML = """
<html>
<head><title>Test Page</title></head>
<body>
  <nav>Navigation stuff</nav>
  <article>
    <h1>Important Article</h1>
    <p>This is the main content of the article.</p>
    <p>It has <a href="https://external.com/ref">an external link</a> worth following.</p>
    <img src="https://example.com/chart.png" alt="chart">
  </article>
  <footer>Footer stuff</footer>
</body>
</html>
"""


def test_extract_text_returns_content():
    text = extract_text(SAMPLE_HTML, url="https://example.com/article")
    assert "main content" in text.lower()
    assert "Important Article" in text


def test_extract_text_from_empty():
    text = extract_text("", url="https://example.com")
    assert text == ""


def test_extract_outlinks():
    links = extract_outlinks(SAMPLE_HTML, base_url="https://example.com/article")
    assert "https://external.com/ref" in links


def test_extract_outlinks_filters_internal():
    html = '<a href="/internal">int</a><a href="https://other.com">ext</a>'
    links = extract_outlinks(html, base_url="https://example.com")
    # Only external links
    assert "https://other.com" in links
    assert not any("example.com" in l for l in links)
