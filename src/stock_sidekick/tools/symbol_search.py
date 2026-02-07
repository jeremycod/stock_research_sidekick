from __future__ import annotations

import os
from typing import List

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from ..state import SymbolMatch

ALPHAVANTAGE_BASE = "https://www.alphavantage.co/query"

@retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=0.7, min=0.7, max=8))
async def search_symbol(keywords: str) -> List[SymbolMatch]:
    """
    Search for ticker symbols using Alpha Vantage SYMBOL_SEARCH.

    Args:
        keywords: Company name or partial ticker to search for

    Returns:
        List of SymbolMatch objects, sorted by match score (best first)
    """
    api_key = os.getenv("ALPHAVANTAGE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing ALPHAVANTAGE_API_KEY in environment")

    params = {
        "function": "SYMBOL_SEARCH",
        "keywords": keywords,
        "apikey": api_key,
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(ALPHAVANTAGE_BASE, params=params)
        resp.raise_for_status()
        data = resp.json()

    matches = data.get("bestMatches")
    if not isinstance(matches, list):
        note = data.get("Note") or data.get("Information") or str(data)[:200]
        raise RuntimeError(f"Alpha Vantage symbol search failed: {note}")

    results: List[SymbolMatch] = []
    for match in matches:
        try:
            results.append(
                SymbolMatch(
                    symbol=match["1. symbol"],
                    name=match["2. name"],
                    type=match["3. type"],
                    region=match["4. region"],
                    currency=match["8. currency"],
                    match_score=float(match["9. matchScore"]),
                )
            )
        except (KeyError, ValueError) as e:
            # Skip malformed entries
            continue

    # Sort by match score descending (best first)
    results.sort(key=lambda m: m.match_score, reverse=True)
    return results
