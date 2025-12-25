from __future__ import annotations

from typing import List, Optional, Tuple
import re


def parse_query_to_fts(query: str) -> Tuple[str, List[str]]:
    """
    - quoted phrases "exact phrase"
    - AND/OR (uppercase OR recognized; AND is default)
    - terms split by whitespace
    Returns: fts_query, list of terms for highlighting
    """
    query = query.strip()
    if not query:
        return "", []
    tmp = re.split(r'(".*?")|\s+', query)
    tokens = [t for t in tmp if t and not t.isspace()]

    fts_parts: List[str] = []
    hl_terms: List[str] = []
    for t in tokens:
        if t.upper() == "OR":
            fts_parts.append("OR")
            continue
        if t.upper() == "AND":
            continue
        if t.startswith('"') and t.endswith('"'):
            fts_parts.append(f'"{t[1:-1]}"')
            hl_terms.append(t[1:-1])
        else:
            fts_parts.append(t)
            hl_terms.append(t)
    return " ".join(fts_parts), [t for t in hl_terms if t]