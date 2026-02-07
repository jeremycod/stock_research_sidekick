from __future__ import annotations

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field

Depth = Literal["quick", "standard", "deep"]

class NewsItem(BaseModel):
    id: str
    title: str
    url: str
    source: Optional[str] = None
    published_at: Optional[str] = None
    snippet: Optional[str] = None

class Theme(BaseModel):
    name: str
    ids: List[str]

class ThemeSummary(BaseModel):
    theme: str
    bullets: List[str]
    why_it_matters: str
    citations: List[Dict[str, str]]  # {"title":..., "url":...}

class ResearchPlan(BaseModel):
    need_prices: bool = True
    need_news: bool = True
    news_limit: int = 20
    queries: List[str] = Field(default_factory=list)

class PricePoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    adjusted_close: float
    volume: float

class PriceFeatures(BaseModel):
    latest_close: float
    pct_change: float
    volatility: float
    max_drawdown: float

class SymbolMatch(BaseModel):
    symbol: str
    name: str
    type: str  # "Equity", "ETF", etc.
    region: str
    currency: str
    match_score: float

class GraphState(BaseModel):
    ticker: str
    window_days: int
    depth: Depth = "standard"
    debug: bool = False
    auto: bool = False  # Skip interactive prompts
    refresh_ticker: bool = False  # Bypass ticker cache
    exchange: Optional[str] = None  # Preferred exchange (e.g., "NYSE", "NASDAQ", "HK")

    plan: Optional[ResearchPlan] = None

    price_series: List[PricePoint] = Field(default_factory=list)
    price_features: Optional[PriceFeatures] = None

    news_results: List[NewsItem] = Field(default_factory=list)
    news_filtered: List[NewsItem] = Field(default_factory=list)

    themes: List[Theme] = Field(default_factory=list)
    theme_summaries: List[ThemeSummary] = Field(default_factory=list)

    brief_md: Optional[str] = None
    errors: List[str] = Field(default_factory=list)
