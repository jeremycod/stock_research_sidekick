from __future__ import annotations

from langgraph.graph import StateGraph, END

from .state import GraphState
from .nodes.resolve_ticker import resolve_ticker
from .nodes.normalize_input import normalize_input
from .nodes.plan_research import plan_research
from .nodes.fetch_prices import fetch_prices
from .nodes.compute_price_features import compute_price_features
from .nodes.fetch_news import fetch_news
from .nodes.dedupe_news import dedupe_news
from .nodes.cluster_themes import cluster_themes
from .nodes.summarize_themes import summarize_themes
from .nodes.compose_brief import compose_brief
from .nodes.validate_brief import validate_brief

def build_graph():
    g = StateGraph(GraphState)

    g.add_node("resolve_ticker", resolve_ticker)
    g.add_node("normalize_input", normalize_input)
    g.add_node("plan_research", plan_research)
    g.add_node("fetch_prices", fetch_prices)
    g.add_node("compute_price_features", compute_price_features)
    g.add_node("fetch_news", fetch_news)
    g.add_node("dedupe_news", dedupe_news)
    g.add_node("cluster_themes", cluster_themes)
    g.add_node("summarize_themes", summarize_themes)
    g.add_node("compose_brief", compose_brief)
    g.add_node("validate_brief", validate_brief)

    g.set_entry_point("resolve_ticker")
    g.add_edge("resolve_ticker", "normalize_input")
    g.add_edge("normalize_input", "plan_research")
    g.add_edge("plan_research", "fetch_prices")
    g.add_edge("fetch_prices", "compute_price_features")
    g.add_edge("compute_price_features", "fetch_news")
    g.add_edge("fetch_news", "dedupe_news")
    g.add_edge("dedupe_news", "cluster_themes")
    g.add_edge("cluster_themes", "summarize_themes")
    g.add_edge("summarize_themes", "compose_brief")
    g.add_edge("compose_brief", "validate_brief")
    g.add_edge("validate_brief", END)

    return g.compile()
