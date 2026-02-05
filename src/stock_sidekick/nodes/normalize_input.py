from __future__ import annotations
from ..state import GraphState

async def normalize_input(state: GraphState) -> GraphState:
    ticker = state.ticker.strip().upper()
    window_days = 30 if state.window_days not in (7, 30, 90) else state.window_days
    depth = "standard" if state.depth not in ("quick", "standard", "deep") else state.depth

    return state.model_copy(update={
        "ticker": ticker,
        "window_days": window_days,
        "depth": depth,
    })
