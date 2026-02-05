from __future__ import annotations
from ..state import GraphState

async def normalize_input(state: GraphState) -> GraphState:
    state.ticker = state.ticker.strip().upper()
    if state.window_days not in (7, 30, 90):
        state.window_days = 30
    if state.depth not in ("quick", "standard", "deep"):
        state.depth = "standard"
    return state
