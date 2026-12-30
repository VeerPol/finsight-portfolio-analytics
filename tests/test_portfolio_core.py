import pandas as pd
import pytest
from portfolio_core import allocation_by, enrich_holdings, portfolio_summary, validate_holding


def sample():
    return pd.DataFrame([
        {"ticker":"AAA","asset_name":"Alpha","asset_type":"Equity","sector":"Tech","quantity":2,"avg_buy_price":100,"current_price":125},
        {"ticker":"BBB","asset_name":"Beta","asset_type":"ETF","sector":"Index","quantity":3,"avg_buy_price":50,"current_price":40},
    ])


def test_summary_totals_and_return():
    result = portfolio_summary(sample())
    assert result["invested_value"] == 350
    assert result["market_value"] == 370
    assert result["profit_loss"] == 20
    assert result["return_pct"] == pytest.approx(20 / 350 * 100)
    assert result["holdings_count"] == 2


def test_enriched_position_calculations():
    result = enrich_holdings(sample())
    assert result.loc[0, "market_value"] == 250
    assert result.loc[1, "profit_loss"] == -30


def test_allocation_weights_sum_to_100():
    assert allocation_by(sample(), "asset_type")["weight_pct"].sum() == pytest.approx(100)


def test_rejects_non_positive_quantity():
    holding = {"ticker":"ABC","asset_name":"Example","asset_type":"Equity","sector":"Tech","quantity":0,"avg_buy_price":10,"current_price":12}
    with pytest.raises(ValueError):
        validate_holding(holding)


def test_empty_portfolio_is_safe():
    columns = ["ticker","asset_name","asset_type","sector","quantity","avg_buy_price","current_price"]
    result = portfolio_summary(pd.DataFrame(columns=columns))
    assert result["market_value"] == 0
    assert result["holdings_count"] == 0
