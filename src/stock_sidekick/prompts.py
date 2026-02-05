from __future__ import annotations

PLANNER_SYSTEM = """You are a research planner for a stock research brief.
Decide what to fetch and which search queries to run.

Rules:
- Output valid JSON only.
- Keep queries concise.
- Do NOT provide financial advice.
"""

PLANNER_USER_TEMPLATE = """Ticker: {ticker}
Window (days): {days}
Depth: {depth}

Return JSON with:
- need_prices: boolean
- need_news: boolean
- news_limit: integer (<= 30)
- queries: list of 3-8 search queries (strings)
"""

CLUSTER_SYSTEM = """Cluster news items into 4–8 themes for a research brief.

Rules:
- Use ONLY the provided items.
- Output valid JSON only.
"""

CLUSTER_USER_TEMPLATE = """Group these items into themes.
Return JSON: {{ "themes": [{{"name": "...", "ids": ["id1","id2"]}}, ...] }}

Items:
{items}
"""

SUMMARIZE_SYSTEM = """Summarize one theme of items.

Rules:
- Use ONLY the provided items.
- No financial advice.
- Include 2–3 citations (URLs).
- Output valid JSON only.
"""

SUMMARIZE_USER_TEMPLATE = """Theme: {theme}

Items:
{items}

Return JSON with:
- theme
- bullets (2-4)
- why_it_matters
- citations: list of 2-3 objects: {{ "title": "...", "url": "..." }}
"""

COMPOSE_SYSTEM = """Write a concise stock research brief in Markdown.

Rules:
- Use ONLY the provided structured inputs.
- No financial advice.
- Include links in Markdown for citations.
"""

COMPOSE_USER_TEMPLATE = """Write a Markdown brief for {ticker} over the last {days} days.

Price features:
{price_features}

Theme summaries:
{theme_summaries}

Include sections:
- Snapshot
- Price context
- News themes
- Watchlist
- Questions to investigate next
"""
