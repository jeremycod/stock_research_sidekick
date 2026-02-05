from __future__ import annotations

import os
import hashlib
from typing import List

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from ..state import NewsItem

SERPER_URL = "https://google.serper.dev/search"

def _id_for(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()[:10]

@retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=0.7, min=0.7, max=8))
async def serper_search(query: str, num: int = 10) -> List[NewsItem]:
    api_key = os.getenv("SERPER_API_KEY")
    if not api_key:
        raise RuntimeError("Missing SERPER_API_KEY in environment")

    headers = {"X-API-KEY": api_key, "Content-Type": "application/json"}
    payload = {"q": query, "num": int(num)}

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(SERPER_URL, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    organic = data.get("organic") or []
    out: List[NewsItem] = []
    for item in organic:
        url = item.get("link")
        title = item.get("title")
        if not url or not title:
            continue
        out.append(
            NewsItem(
                id=_id_for(str(url)),
                title=str(title),
                url=str(url),
                source=item.get("source"),
                published_at=item.get("date"),
                snippet=item.get("snippet"),
            )
        )
    return out
