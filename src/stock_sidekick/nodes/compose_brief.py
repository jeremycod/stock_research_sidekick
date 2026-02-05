from __future__ import annotations

import json
from openai import AsyncOpenAI

from ..state import GraphState
from ..prompts import COMPOSE_SYSTEM, COMPOSE_USER_TEMPLATE

async def compose_brief(state: GraphState) -> GraphState:
    client = AsyncOpenAI()

    price_features = state.price_features.model_dump() if state.price_features else {}
    theme_summaries = [ts.model_dump() for ts in (state.theme_summaries or [])]

    user = COMPOSE_USER_TEMPLATE.format(
        ticker=state.ticker,
        days=state.window_days,
        price_features=json.dumps(price_features, indent=2),
        theme_summaries=json.dumps(theme_summaries, indent=2),
    )

    resp = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": COMPOSE_SYSTEM}, {"role": "user", "content": user}],
    )

    brief_md = (resp.choices[0].message.content or "").strip()
    return state.model_copy(update={"brief_md": brief_md})
