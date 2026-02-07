# Project guide: Stock Research Sidekick

This is a **starter repo** for practicing **LangGraph** with tool-using agents.
It generates a grounded **stock research brief** using:
- Alpha Vantage (market data)
- Serper (news/search)

## What you build

Input:
- ticker (`AAPL`)
- window_days (7/30/90)
- depth (`quick|standard|deep`)

Output:
- Markdown brief:
  - price context (return, volatility proxy, drawdown)
  - recent news grouped into themes (with links)
  - watchlist + questions to investigate next

Non-goals:
- no buy/sell advice
- no price prediction

---

## Node graph (MVP)

1. normalize_input (code)
2. plan_research (LLM → JSON plan)
3. fetch_prices (tool → Alpha Vantage)
4. compute_price_features (code)
5. fetch_news (tool → Serper)
6. dedupe_news (code)
7. cluster_themes (LLM → JSON themes)
8. summarize_themes (LLM → JSON summaries w/ citations)
9. compose_brief (LLM → Markdown)
10. validate_brief (code)

---

## Implementation steps

### Step 1 — Install + configure
1) `pip install -e .`
2) Create `.env` with keys:
   - `ALPHAVANTAGE_API_KEY`
   - `SERPER_API_KEY`
   - `OPENAI_API_KEY`

### Step 2 — Run a brief
```bash
stock-sidekick --ticker AAPL --days 30 --depth standard
```

### Step 3 — Debug artifacts
Run with `--debug` to dump full state JSON in `./outputs/debug/`.

### Step 4 — Extend (optional)
- Add caching (sqlite or file cache)
- Add “deep” mode queries (regulation, lawsuits, supply chain)
- Add EDGAR filings tool for “Risks” section

---

## Testing

You can test without API calls:
- write fixtures for tool responses
- test deterministic nodes:
  - price feature computations
  - news dedupe
  - brief validator
