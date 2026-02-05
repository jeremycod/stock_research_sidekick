from __future__ import annotations
from ..state import GraphState

def _norm_title(s: str) -> str:
    return " ".join((s or "").lower().split())

async def dedupe_news(state: GraphState) -> GraphState:
    seen_url = set()
    seen_title = set()
    out = []
    for item in state.news_results:
        if item.url in seen_url:
            continue
        t = _norm_title(item.title)
        if t in seen_title:
            continue
        seen_url.add(item.url)
        seen_title.add(t)
        out.append(item)
    return state.model_copy(update={"news_filtered": out})
