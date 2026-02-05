from __future__ import annotations

import math
from ..state import GraphState, PriceFeatures

def _pct(a: float, b: float) -> float:
    return 0.0 if b == 0 else (a - b) / b * 100.0

async def compute_price_features(state: GraphState) -> GraphState:
    if not state.price_series:
        return state

    series = state.price_series[:]
    series.sort(key=lambda p: p.date)  # oldest -> newest

    window = series[-state.window_days :] if len(series) >= state.window_days else series
    if len(window) < 2:
        return state

    latest = window[-1].adjusted_close
    earliest = window[0].adjusted_close
    pct_change = _pct(latest, earliest)

    rets = []
    for i in range(1, len(window)):
        prev = window[i - 1].adjusted_close
        cur = window[i].adjusted_close
        if prev > 0:
            rets.append((cur - prev) / prev)

    if len(rets) >= 2:
        mean = sum(rets) / len(rets)
        var = sum((r - mean) ** 2 for r in rets) / (len(rets) - 1)
        volatility = math.sqrt(var) * 100.0
    else:
        volatility = 0.0

    peak = window[0].adjusted_close
    max_dd = 0.0
    for p in window:
        peak = max(peak, p.adjusted_close)
        dd = (p.adjusted_close - peak) / peak * 100.0
        max_dd = min(max_dd, dd)

    price_features = PriceFeatures(
        latest_close=float(latest),
        pct_change=float(pct_change),
        volatility=float(volatility),
        max_drawdown=float(max_dd),
    )
    return state.model_copy(update={"price_features": price_features})
