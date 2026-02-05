from __future__ import annotations

import json
from openai import AsyncOpenAI

from ..state import GraphState, ThemeSummary
from ..prompts import SUMMARIZE_SYSTEM, SUMMARIZE_USER_TEMPLATE

async def summarize_themes(state: GraphState) -> GraphState:
    if not state.themes:
        return state

    item_by_id = {it.id: it for it in (state.news_filtered or [])}
    client = AsyncOpenAI()

    summaries: list[ThemeSummary] = []
    errors = state.errors[:]

    for theme in state.themes:
        items = []
        for _id in theme.ids:
            it = item_by_id.get(_id)
            if it:
                items.append({"id": it.id, "title": it.title, "url": it.url, "snippet": it.snippet, "source": it.source, "date": it.published_at})

        if not items:
            continue

        user = SUMMARIZE_USER_TEMPLATE.format(theme=theme.name, items=json.dumps(items, ensure_ascii=False))
        resp = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": SUMMARIZE_SYSTEM}, {"role": "user", "content": user}],
            response_format={"type": "json_object"},
        )

        content = resp.choices[0].message.content or "{}"
        try:
            raw = json.loads(content)
            summaries.append(ThemeSummary(**raw))
        except Exception as e:
            errors.append(f"summarize_json_parse_error[{theme.name}]: {e}")
            summaries.append(
                ThemeSummary(
                    theme=theme.name,
                    bullets=[f"Coverage cluster: {theme.name}"],
                    why_it_matters="This theme appeared in recent coverage.",
                    citations=[{"title": items[0]["title"], "url": items[0]["url"]}],
                )
            )

    return state.model_copy(update={"theme_summaries": summaries, "errors": errors})
