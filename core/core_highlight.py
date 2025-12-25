from __future__ import annotations

import html
import re
from typing import List, Tuple

from .config import HIGHLIGHT_COLOR


def escape_html(s: str) -> str:
    return html.escape(s, quote=True)


def build_highlighted_html(line: str, terms: List[str], accent_insensitive: bool = False, normalized_line: str | None = None, snippet_html: str | None = None) -> str:
    """
    If snippet_html is provided (from FTS5 snippet), prefer it (already contains <mark>).
    Otherwise, perform regex-based highlighting (case-insensitive; approximate for accent-insensitive).
    """
    if snippet_html:
        # wrap directly (snippet already uses <mark>)
        return snippet_html

    if not terms or not line:
        return escape_html(line)

    if accent_insensitive and normalized_line is not None:
        pattern = "(" + "|".join(re.escape(t) for t in terms if t) + ")"
        highlights: List[Tuple[int, int]] = []
        for m in re.finditer(pattern, normalized_line, flags=re.I):
            seg = m.group(0)
            start = _find_ci(line, seg)
            if start != -1:
                highlights.append((start, start + len(seg)))
        return _apply_spans(line, highlights)

    pattern = "(" + "|".join(re.escape(t) for t in terms if t) + ")"
    highlights: List[Tuple[int, int]] = []
    for m in re.finditer(pattern, line, flags=re.I):
        highlights.append((m.start(), m.end()))
    return _apply_spans(line, highlights)


def _find_ci(text: str, needle: str) -> int:
    try:
        return text.lower().index(needle.lower())
    except ValueError:
        return -1


def _apply_spans(text: str, spans: List[Tuple[int, int]]) -> str:
    if not spans:
        return escape_html(text)
    spans.sort()
    merged: List[Tuple[int, int]] = []
    cur_s, cur_e = spans[0]
    for s, e in spans[1:]:
        if s <= cur_e:
            cur_e = max(cur_e, e)
        else:
            merged.append((cur_s, cur_e))
            cur_s, cur_e = s, e
    merged.append((cur_s, cur_e))

    out = []
    last = 0
    for s, e in merged:
        out.append(escape_html(text[last:s]))
        out.append(f'<span style="background-color:{HIGHLIGHT_COLOR}">')
        out.append(escape_html(text[s:e]))
        out.append("</span>")
        last = e
    out.append(escape_html(text[last:]))
    return "".join(out)