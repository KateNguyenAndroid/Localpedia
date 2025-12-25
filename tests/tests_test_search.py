from __future__ import annotations

from core.search import parse_query_to_fts


def test_parse_query_to_fts():
    q, terms = parse_query_to_fts('"exact phrase" python OR java')
    assert 'OR' in q
    assert '"exact phrase"' in q
    assert 'python' in q
    assert 'java' in q
    assert "exact phrase" in terms and "python" in terms and "java" in terms