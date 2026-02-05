from __future__ import annotations

import os
from typing import List

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from ..state import PricePoint

ALPHAVANTAGE_BASE = "https://www.alphavantage.co/query"

@retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=0.7, min=0.7, max=8))
async def fetch_daily_adjusted(symbol: str) -> List[PricePoint]:
    api_key = os.getenv("ALPHAVANTAGE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing ALPHAVANTAGE_API_KEY in environment")

    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "outputsize": "compact",
        "apikey": api_key,
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(ALPHAVANTAGE_BASE, params=params)
        resp.raise_for_status()
        data = resp.json()

    ts = data.get("Time Series (Daily)")
    if not isinstance(ts, dict):
        note = data.get("Note") or data.get("Information") or str(data)[:200]
        raise RuntimeError(f"Alpha Vantage response missing time series: {note}")

    out: List[PricePoint] = []
    for date, row in ts.items():
        close_price = float(row["4. close"])
        out.append(
            PricePoint(
                date=date,
                open=float(row["1. open"]),
                high=float(row["2. high"]),
                low=float(row["3. low"]),
                close=close_price,
                adjusted_close=close_price,  # Use close as adjusted_close for free tier
                volume=float(row["5. volume"]),
            )
        )

    out.sort(key=lambda p: p.date, reverse=True)  # newest first
    return out
