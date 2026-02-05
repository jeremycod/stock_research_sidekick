from __future__ import annotations

import json
from openai import AsyncOpenAI

from ..state import GraphState, ResearchPlan
from ..prompts import PLANNER_SYSTEM, PLANNER_USER_TEMPLATE

async def plan_research(state: GraphState) -> GraphState:
    client = AsyncOpenAI()
    user = PLANNER_USER_TEMPLATE.format(ticker=state.ticker, days=state.window_days, depth=state.depth)

    resp = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": PLANNER_SYSTEM},
            {"role": "user", "content": user},
        ],
        response_format={"type": "json_object"},
    )

    content = resp.choices[0].message.content or "{}"
    try:
        raw = json.loads(content)
        state.plan = ResearchPlan(**raw)
    except Exception as e:
        state.errors.append(f"planner_json_parse_error: {e}")
        state.plan = ResearchPlan(
            need_prices=True,
            need_news=True,
            news_limit=20,
            queries=[f"{state.ticker} earnings", f"{state.ticker} news", f"{state.ticker} company"],
        )

    if not state.plan.queries:
        state.plan.queries = [f"{state.ticker} earnings", f"{state.ticker} news", f"{state.ticker} company"]

    return state
