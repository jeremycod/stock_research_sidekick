from __future__ import annotations
from ..state import GraphState, NewsItem
from ..tools.serper import serper_search

async def fetch_news(state: GraphState) -> GraphState:
    if not state.plan or not state.plan.need_news:
        return state

    limit = max(5, min(int(state.plan.news_limit), 30))
    per_query = max(5, min(10, limit // max(1, len(state.plan.queries))))

    results: list[NewsItem] = []
    for q in state.plan.queries:
        items = await serper_search(q, num=per_query)
        results.extend(items)
        if len(results) >= limit:
            break

    news_results = results[:limit]
    return state.model_copy(update={"news_results": news_results})
