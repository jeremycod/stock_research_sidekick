from __future__ import annotations

import json
from openai import AsyncOpenAI

from ..state import GraphState, Theme
from ..prompts import CLUSTER_SYSTEM, CLUSTER_USER_TEMPLATE

async def cluster_themes(state: GraphState) -> GraphState:
    items = state.news_filtered or []
    if len(items) < 3:
        return state

    rows = [{"id": it.id, "title": it.title, "snippet": it.snippet, "source": it.source, "url": it.url} for it in items]
    user = CLUSTER_USER_TEMPLATE.format(items=json.dumps(rows, ensure_ascii=False))

    client = AsyncOpenAI()
    resp = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": CLUSTER_SYSTEM}, {"role": "user", "content": user}],
        response_format={"type": "json_object"},
    )

    content = resp.choices[0].message.content or "{}"
    errors = state.errors[:]
    themes = []

    try:
        raw = json.loads(content)
        themes_raw = raw.get("themes") or []
        themes = [Theme(**t) for t in themes_raw]
    except Exception as e:
        errors.append(f"cluster_json_parse_error: {e}")
        themes = [Theme(name="Recent coverage", ids=[it.id for it in items])]

    return state.model_copy(update={"themes": themes, "errors": errors})
