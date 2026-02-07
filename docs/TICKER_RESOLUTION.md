# Ticker Resolution Features

## Overview

The Stock Research Sidekick now includes advanced ticker resolution capabilities that make it easy to research international stocks without manually looking up ticker symbols.

## Features

### 1. Company Name Resolution

Enter company names directly instead of ticker symbols:

```bash
stock-sidekick --ticker "Taiwan Semiconductor" --days 30
stock-sidekick --ticker "Alibaba Group" --days 7 --depth quick
stock-sidekick --ticker "Samsung Electronics" --days 90
```

The system automatically:
- Detects if input is a company name vs ticker symbol
- Searches Alpha Vantage for matching ticker symbols
- Selects the best match (prefers US exchanges/ADRs for Alpha Vantage compatibility)

### 2. Interactive Ticker Selection

When multiple matches are found, choose which ticker to use:

```bash
stock-sidekick --ticker "Apple"

# Output:
Multiple ticker symbols found:
1. AAPL     - Apple Inc                                        (United States)
2. AAPL.MX  - Apple Inc                                        (Mexico)
3. APC.DE   - Apple Inc                                        (Germany)

Press Enter for #1 (recommended), or enter 1-3:
```

### 3. Automatic Mode (--auto)

Skip interactive prompts and auto-select the best match:

```bash
stock-sidekick --ticker "Taiwan Semiconductor" --days 30 --auto
```

Perfect for:
- Batch processing
- Scripts and automation
- When you trust the automatic selection

### 4. Exchange Preference (--exchange)

Prefer specific exchanges when multiple matches exist:

```bash
stock-sidekick --ticker "Samsung" --exchange Korea
stock-sidekick --ticker "Tencent" --exchange HK
stock-sidekick --ticker "Taiwan Semi" --exchange NYSE
```

Supported exchange hints:
- US: `NYSE`, `NASDAQ`, `United States`
- Hong Kong: `HK`, `Hong Kong`
- Taiwan: `TW`, `Taiwan`
- Korea: `KS`, `Korea`
- And many more...

### 5. Ticker Cache

Resolved ticker symbols are cached locally at `~/.stock_sidekick/ticker_cache.json`:

```bash
# First run - searches Alpha Vantage
stock-sidekick --ticker "Taiwan Semiconductor" --days 30
# Output: Resolved 'Taiwan Semiconductor' → TSM

# Second run - uses cache (instant)
stock-sidekick --ticker "Taiwan Semiconductor" --days 30
# Output: [Cache] Resolved 'Taiwan Semiconductor' → TSM
```

Benefits:
- Faster repeated lookups
- Reduces API calls
- Case-insensitive matching

#### Refresh Cache

Force a new search, bypassing the cache:

```bash
stock-sidekick --ticker "Taiwan Semiconductor" --days 30 --refresh-ticker
```

#### Clear Cache

Manually clear the cache:

```bash
rm ~/.stock_sidekick/ticker_cache.json
```

### 6. Multi-Ticker Support

Process multiple stocks in one command:

```bash
stock-sidekick --ticker "Taiwan Semiconductor,Tencent,Samsung" --days 7 --auto

# Output:
Processing 3 stocks: Taiwan Semiconductor, Tencent, Samsung
================================================================================
Processing 1/3: Taiwan Semiconductor
================================================================================
Resolved 'Taiwan Semiconductor' → TSM
[...generates TSM brief...]

================================================================================
Processing 2/3: Tencent
================================================================================
Resolved 'Tencent' → TCEHY
[...generates TCEHY brief...]

================================================================================
Processing 3/3: Samsung
================================================================================
Resolved 'Samsung' → SSNLF
[...generates SSNLF brief...]

================================================================================
Completed processing 3 stocks
================================================================================
```

Each stock gets its own brief saved to `outputs/`.

## Command Reference

### Basic Usage

```bash
# Company name (interactive selection if multiple matches)
stock-sidekick --ticker "Company Name" --days 30

# Ticker symbol (no resolution needed)
stock-sidekick --ticker AAPL --days 30
```

### Advanced Usage

```bash
# Auto-select best match (no interaction)
stock-sidekick --ticker "Taiwan Semiconductor" --auto

# Prefer specific exchange
stock-sidekick --ticker "Samsung" --exchange Korea --auto

# Refresh cached ticker resolution
stock-sidekick --ticker "Alibaba" --refresh-ticker

# Process multiple stocks
stock-sidekick --ticker "AAPL,MSFT,GOOGL" --days 7 --auto

# Mix company names and tickers
stock-sidekick --ticker "Taiwan Semiconductor,BABA,NetEase" --days 30 --auto
```

### Combining Flags

```bash
# Multi-ticker with exchange preference and auto-selection
stock-sidekick --ticker "Samsung,Tencent,TSMC" \
  --exchange NYSE \
  --auto \
  --days 30 \
  --depth standard

# Process portfolio with cache refresh
stock-sidekick --ticker "Taiwan Semi,Alibaba,Tencent,Samsung,NetEase" \
  --refresh-ticker \
  --auto \
  --days 7 \
  --depth quick
```

## Technical Details

### Detection Heuristic

The system detects if input is a company name using these rules:

1. **Contains spaces** → Company name (e.g., "Taiwan Semiconductor")
2. **Short (≤5 chars) + uppercase** → Ticker (e.g., "AAPL", "TSM")
3. **Long (>5 chars) + has lowercase** → Company name (e.g., "Alibaba")
4. **Contains company suffix** → Company name (e.g., "Apple Inc", "Samsung Ltd")

### Selection Preference Order

When multiple matches are found:

1. **Preferred exchange** (if --exchange specified)
2. **US exchanges** (NYSE, NASDAQ) - best Alpha Vantage compatibility
3. **Highest match score** from Alpha Vantage

### Cache Structure

Cache file: `~/.stock_sidekick/ticker_cache.json`

```json
{
  "taiwan semiconductor": {
    "symbol": "TSM",
    "name": "Taiwan Semiconductor Manufacturing",
    "type": "Equity",
    "region": "United States",
    "currency": "USD",
    "match_score": 0.7407
  },
  "alibaba group": {
    "symbol": "BABA",
    "name": "Alibaba Group Holding Ltd",
    "type": "Equity",
    "region": "United States",
    "currency": "USD",
    "match_score": 0.8571
  }
}
```

## Examples for Your Portfolio

Based on your holdings:

```bash
# Individual stocks
stock-sidekick --ticker "Taiwan Semiconductor" --days 30 --auto
stock-sidekick --ticker "Tencent Holdings" --days 30 --auto
stock-sidekick --ticker "Samsung Electronics" --days 30 --auto
stock-sidekick --ticker "Alibaba Group" --days 30 --auto
stock-sidekick --ticker "SK Hynix" --days 30 --auto
stock-sidekick --ticker "NetEase" --days 30 --auto
stock-sidekick --ticker "Hanwha Aerospace" --days 30 --auto
stock-sidekick --ticker "Qatar National Bank" --days 30 --auto

# All at once (batch processing)
stock-sidekick --ticker "Taiwan Semiconductor,Tencent Holdings,Samsung Electronics,Alibaba Group,SK Hynix,NetEase,Hanwha Aerospace,Qatar National Bank" \
  --days 30 \
  --depth standard \
  --auto
```

## Files Added/Modified

**New Files:**
- `src/stock_sidekick/tools/symbol_search.py` - Alpha Vantage SYMBOL_SEARCH API
- `src/stock_sidekick/tools/ticker_cache.py` - Local ticker caching
- `src/stock_sidekick/nodes/resolve_ticker.py` - Ticker resolution logic
- `docs/TICKER_RESOLUTION.md` - This documentation

**Modified Files:**
- `src/stock_sidekick/state.py` - Added SymbolMatch model and new flags
- `src/stock_sidekick/graph.py` - Added resolve_ticker node to pipeline
- `src/stock_sidekick/cli.py` - Added new CLI flags and multi-ticker support

## Limitations

1. **Alpha Vantage Coverage**: Some international stocks may not be found
2. **API Rate Limits**: Multiple searches count toward Alpha Vantage rate limits
3. **US Exchange Preference**: Automatically prefers US ADRs for better data quality
4. **Interactive Mode**: Requires terminal input (use --auto for scripts)

## Future Enhancements

Potential future improvements:
- Yahoo Finance fallback for better international coverage
- Fuzzy matching for misspelled company names
- Support for isin/CUSIP identifiers
- Historical ticker symbol tracking (for renamed companies)
- Bulk cache warming from portfolio files
