# Stock Research Sidekick

A small **LangGraph** project that generates a grounded stock research brief using:
- **Alpha Vantage** for daily adjusted price data
- **Serper** for search/news results

The design is intentionally hybrid:
- tools fetch facts (prices + links)
- the LLM clusters and summarizes into a brief (no buy/sell advice)

## Quick start

```bash
pip install -e .
```

Create a `.env` file:

```bash
ALPHAVANTAGE_API_KEY=...
SERPER_API_KEY=...
OPENAI_API_KEY=...
```

Run:

```bash
stock-sidekick --ticker AAPL --days 30 --depth standard
```

Outputs:
- Markdown printed to terminal
- Saved to `./outputs/<ticker>_<days>d.md`

See `docs/PROJECT_GUIDE.md` for the full walkthrough.
