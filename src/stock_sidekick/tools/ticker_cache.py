from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from ..state import SymbolMatch


def get_cache_path() -> Path:
    """Get the path to the ticker cache file."""
    cache_dir = Path.home() / ".stock_sidekick"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / "ticker_cache.json"


def load_cache() -> dict:
    """Load the ticker cache from disk."""
    cache_path = get_cache_path()
    if not cache_path.exists():
        return {}

    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        # If cache is corrupted, return empty dict
        return {}


def save_cache(cache: dict) -> None:
    """Save the ticker cache to disk."""
    cache_path = get_cache_path()
    try:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2, ensure_ascii=False)
    except IOError:
        # Fail silently if we can't write cache
        pass


def get_cached_ticker(query: str) -> Optional[SymbolMatch]:
    """
    Get a cached ticker resolution for a query.

    Args:
        query: The company name or search query (case-insensitive)

    Returns:
        SymbolMatch if found in cache, None otherwise
    """
    cache = load_cache()
    key = query.lower().strip()

    if key in cache:
        try:
            return SymbolMatch(**cache[key])
        except (KeyError, TypeError, ValueError):
            # Invalid cache entry, ignore it
            return None

    return None


def cache_ticker(query: str, match: SymbolMatch) -> None:
    """
    Cache a ticker resolution.

    Args:
        query: The company name or search query
        match: The resolved SymbolMatch
    """
    cache = load_cache()
    key = query.lower().strip()
    cache[key] = match.model_dump()
    save_cache(cache)


def clear_cache() -> None:
    """Clear the entire ticker cache."""
    cache_path = get_cache_path()
    if cache_path.exists():
        cache_path.unlink()
