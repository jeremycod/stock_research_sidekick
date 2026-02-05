from __future__ import annotations
from ..state import GraphState
from ..tools.alphavantage import fetch_daily_adjusted

async def fetch_prices(state: GraphState) -> GraphState:
    if not state.plan or not state.plan.need_prices:
        return state
    series = await fetch_daily_adjusted(state.ticker)
    price_series = series[: max(120, state.window_days + 5)]
    return state.model_copy(update={"price_series": price_series})
