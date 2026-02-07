from __future__ import annotations

from typing import List, Optional

from ..state import GraphState, SymbolMatch
from ..tools.symbol_search import search_symbol
from ..tools.ticker_cache import get_cached_ticker, cache_ticker


def is_likely_company_name(input_str: str) -> bool:
    """
    Heuristic to detect if input is a company name rather than a ticker.

    Returns True if the input likely represents a company name:
    - Contains spaces (e.g., "Taiwan Semiconductor")
    - Is longer than 5 characters and contains lowercase letters
    - Contains common company suffixes

    Returns False if it looks like a ticker:
    - Short (1-5 chars)
    - All uppercase with no spaces
    """
    stripped = input_str.strip()

    # Contains spaces? Likely a company name
    if " " in stripped:
        return True

    # Short and uppercase? Likely a ticker
    if len(stripped) <= 5 and stripped.isupper():
        return False

    # Long and contains lowercase? Likely a company name
    if len(stripped) > 5 and any(c.islower() for c in stripped):
        return True

    # Contains common company suffixes
    company_suffixes = [
        "inc", "ltd", "corp", "corporation", "company", "co",
        "holdings", "group", "technologies", "tech", "systems"
    ]
    lower_input = stripped.lower()
    if any(suffix in lower_input for suffix in company_suffixes):
        return True

    # Default: assume it's a ticker if ambiguous
    return False


def select_best_match(
    matches: List[SymbolMatch],
    preferred_exchange: Optional[str] = None,
    auto: bool = False
) -> Optional[SymbolMatch]:
    """
    Select the best ticker match from search results.

    If auto=False and multiple good matches exist, prompts user to choose interactively.
    If auto=True, automatically selects based on preference order.

    Preference order:
    1. Preferred exchange (if specified via --exchange flag)
    2. US exchanges (NYSE, NASDAQ) - best compatibility with Alpha Vantage
    3. Major international exchanges (Hong Kong, Taiwan, Korea)
    4. Highest match score

    Args:
        matches: List of SymbolMatch objects sorted by match score
        preferred_exchange: Optional preferred exchange (e.g., "NYSE", "HK")
        auto: If True, skip interactive selection

    Returns:
        Selected SymbolMatch or None if no matches
    """
    if not matches:
        return None

    # Filter by preferred exchange if specified
    if preferred_exchange:
        exchange_matches = [
            m for m in matches
            if preferred_exchange.upper() in m.symbol.upper() or
               preferred_exchange.upper() in m.region.upper()
        ]
        if exchange_matches:
            matches = exchange_matches

    # If only one match, return it
    if len(matches) == 1:
        return matches[0]

    # If auto mode or only one strong match, select automatically
    if auto or (len(matches) == 1):
        # Prefer US exchanges (better Alpha Vantage support)
        us_matches = [m for m in matches if m.region == "United States"]
        if us_matches:
            return us_matches[0]
        # Otherwise return the best match by score
        return matches[0]

    # Interactive selection: show top 5 matches
    print("\nMultiple ticker symbols found:")
    display_matches = matches[:5]  # Show max 5 options
    for i, match in enumerate(display_matches, 1):
        print(f"{i}. {match.symbol:8} - {match.name[:50]:50} ({match.region})")

    print(f"\nPress Enter for #1 (recommended), or enter 1-{len(display_matches)}:")

    try:
        choice = input().strip()
        if not choice:  # Default to first option
            return display_matches[0]

        idx = int(choice) - 1
        if 0 <= idx < len(display_matches):
            return display_matches[idx]
        else:
            print(f"Invalid choice. Using default option #1.")
            return display_matches[0]

    except (ValueError, KeyboardInterrupt):
        print("Using default option #1.")
        return display_matches[0]


async def resolve_ticker(state: GraphState) -> GraphState:
    """
    Resolve company names to ticker symbols.

    Features:
    - Checks cache first (unless refresh_ticker=True)
    - If input appears to be a company name, searches for matching ticker symbols
    - Supports interactive selection (unless auto=True)
    - Supports exchange preference (via exchange parameter)
    - Caches successful resolutions

    Updates state.ticker with the resolved symbol.
    """
    original_input = state.ticker.strip()

    # Check if input looks like a company name
    if not is_likely_company_name(original_input):
        # Input looks like a ticker already, no resolution needed
        return state

    # Check cache first (unless refresh requested)
    if not state.refresh_ticker:
        cached = get_cached_ticker(original_input)
        if cached:
            print(f"[Cache] Resolved '{original_input}' → {cached.symbol} "
                  f"({cached.name}, {cached.region})")
            return state.model_copy(update={"ticker": cached.symbol})

    # Search for matching ticker symbols
    try:
        matches = await search_symbol(original_input)

        if not matches:
            # No matches found, keep original input
            return state.model_copy(update={
                "errors": state.errors + [
                    f"No ticker symbols found for '{original_input}'. "
                    f"Please provide a valid ticker symbol."
                ]
            })

        # Select the best match (interactive or automatic)
        best_match = select_best_match(
            matches,
            preferred_exchange=state.exchange,
            auto=state.auto
        )

        if best_match:
            # Cache the resolution
            cache_ticker(original_input, best_match)

            print(f"Resolved '{original_input}' → {best_match.symbol} "
                  f"({best_match.name}, {best_match.region})")

            return state.model_copy(update={"ticker": best_match.symbol})

    except Exception as e:
        # If symbol search fails, continue with original input
        return state.model_copy(update={
            "errors": state.errors + [
                f"Ticker resolution failed: {str(e)}. Using input as-is."
            ]
        })

    return state
