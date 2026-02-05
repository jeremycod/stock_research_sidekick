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
    errors = state.errors[:]
    plan = None

    try:
        raw = json.loads(content)
        plan = ResearchPlan(**raw)
    except Exception as e:
        errors.append(f"planner_json_parse_error: {e}")
        plan = ResearchPlan(
            need_prices=True,
            need_news=True,
            news_limit=20,
            queries=[f"{state.ticker} earnings", f"{state.ticker} news", f"{state.ticker} company"],
        )

    if not plan.queries:
        plan = plan.model_copy(update={
            "queries": [f"{state.ticker} earnings", f"{state.ticker} news", f"{state.ticker} company"]
        })

    return state.model_copy(update={"plan": plan, "errors": errors})
