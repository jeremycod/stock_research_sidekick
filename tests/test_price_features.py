import pytest
from stock_sidekick.state import GraphState, PricePoint
from stock_sidekick.nodes.compute_price_features import compute_price_features

@pytest.mark.asyncio
async def test_compute_price_features_basic():
    s = GraphState(ticker="TEST", window_days=7, depth="quick")
    s.price_series = [
        PricePoint(date="2026-01-01", open=10, high=10, low=10, close=10, adjusted_close=10, volume=1),
        PricePoint(date="2026-01-02", open=11, high=11, low=11, close=11, adjusted_close=11, volume=1),
        PricePoint(date="2026-01-03", open=12, high=12, low=12, close=12, adjusted_close=12, volume=1),
        PricePoint(date="2026-01-04", open=13, high=13, low=13, close=13, adjusted_close=13, volume=1),
    ]
    await compute_price_features(s)
    assert s.price_features is not None
    assert s.price_features.latest_close == 13
