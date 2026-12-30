"""Pure calculation helpers for FinSight."""
import pandas as pd

REQUIRED_COLUMNS = ["ticker", "asset_name", "asset_type", "sector", "quantity", "avg_buy_price", "current_price"]


def validate_holding(holding):
    for field in ("ticker", "asset_name", "asset_type", "sector"):
        if not str(holding.get(field, "")).strip():
            raise ValueError(f"{field.replace('_', ' ').title()} is required.")
    for field in ("quantity", "avg_buy_price", "current_price"):
        try:
            value = float(holding[field])
        except (TypeError, ValueError, KeyError) as exc:
            raise ValueError(f"{field.replace('_', ' ').title()} must be numeric.") from exc
        if value <= 0:
            raise ValueError(f"{field.replace('_', ' ').title()} must be greater than zero.")


def enrich_holdings(holdings):
    result = holdings.copy()
    if result.empty:
        for col in ("invested_value", "market_value", "profit_loss", "return_pct"):
            result[col] = pd.Series(dtype="float64")
        return result
    result["invested_value"] = result["quantity"] * result["avg_buy_price"]
    result["market_value"] = result["quantity"] * result["current_price"]
    result["profit_loss"] = result["market_value"] - result["invested_value"]
    result["return_pct"] = result["profit_loss"] / result["invested_value"].replace(0, float("nan")) * 100
    return result


def portfolio_summary(holdings):
    enriched = enrich_holdings(holdings)
    invested = float(enriched["invested_value"].sum())
    market = float(enriched["market_value"].sum())
    pnl = market - invested
    return {
        "invested_value": invested, "market_value": market, "profit_loss": pnl,
        "return_pct": pnl / invested * 100 if invested else 0.0,
        "holdings_count": int(len(enriched)),
    }


def allocation_by(holdings, column):
    enriched = enrich_holdings(holdings)
    if enriched.empty or column not in enriched.columns:
        return pd.DataFrame(columns=[column, "market_value", "weight_pct"])
    grouped = enriched.groupby(column, dropna=False)["market_value"].sum().reset_index()
    total = float(grouped["market_value"].sum())
    grouped["weight_pct"] = grouped["market_value"] / total * 100 if total else 0.0
    return grouped.sort_values("market_value", ascending=False)
