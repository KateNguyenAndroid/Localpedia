from __future__ import annotations

from core.highlight import build_highlighted_html


def test_highlight_basic():
    line = "Hello Python world"
    html = build_highlighted_html(line, ["python"])
    assert "<span" in html.lower()
    assert "Python" in html

def test_highlight_phrase_multiple_terms():
    line = "Cộng hòa xã hội chủ nghĩa Việt Nam"
    html = build_highlighted_html(line, ["Việt", "Nam"])
    assert "Việt" in html and "Nam" in html

def test_highlight_accent_insensitive():
    line = "Cộng hòa xã hội chủ nghĩa Việt Nam"
    norm = "Cong hoa xa hoi chu nghia Viet Nam"
    html = build_highlighted_html(line, ["Viet", "Nam"], accent_insensitive=True, normalized_line=norm)
    assert "Việt" in html and "Nam" in html

def test_highlight_snippet_passthrough():
    html = build_highlighted_html("", [], snippet_html="a <mark>hit</mark> here")
    assert "<mark>hit</mark>" in html