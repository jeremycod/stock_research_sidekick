from __future__ import annotations

import re
from ..state import GraphState

ADVICE_PATTERNS = [
    r"\b(buy|sell|strong buy|strong sell)\b",
    r"\b(guaranteed|can't miss|sure thing)\b",
    r"\b(price target|target price)\b",
]

async def validate_brief(state: GraphState) -> GraphState:
    if not state.brief_md:
        state.errors.append("brief_missing")
        return state

    txt = state.brief_md
    for pat in ADVICE_PATTERNS:
        txt = re.sub(pat, "[removed]", txt, flags=re.IGNORECASE)

    state.brief_md = txt.strip()

    if state.news_filtered and ("http://" not in txt and "https://" not in txt):
        state.errors.append("no_citations_detected")

    return state
