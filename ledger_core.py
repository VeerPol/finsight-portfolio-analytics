"""Transaction-ledger calculations using the weighted-average cost method."""
import pandas as pd

REQUIRED_TRANSACTION_COLUMNS = ["ticker", "transaction_type", "quantity", "price", "transaction_date"]

def validate_transaction(transaction):
    ticker = str(transaction.get("ticker", "")).strip().upper()
    if not ticker: raise ValueError("Ticker is required.")
    kind = str(transaction.get("transaction_type", "")).strip().upper()
    if kind not in {"BUY", "SELL"}: raise ValueError("Transaction type must be BUY or SELL.")
    for field in ("quantity", "price"):
        try: value = float(transaction[field])
        except (KeyError, TypeError, ValueError) as exc: raise ValueError(f"{field.title()} must be numeric.") from exc
        if value <= 0: raise ValueError(f"{field.title()} must be greater than zero.")
    if not str(transaction.get("transaction_date", "")).strip(): raise ValueError("Transaction date is required.")
    return True

def calculate_ledger(transactions):
    """Calculate positions and realised P/L using weighted-average cost."""
    if transactions.empty:
        return pd.DataFrame(columns=["ticker", "quantity", "average_cost", "cost_basis", "realised_pnl"]), transactions.copy()
    frame = transactions.copy()
    missing = [c for c in REQUIRED_TRANSACTION_COLUMNS if c not in frame.columns]
    if missing: raise ValueError("Missing transaction columns: " + ", ".join(missing))
    frame["ticker"] = frame["ticker"].astype(str).str.strip().str.upper()
    frame["transaction_type"] = frame["transaction_type"].astype(str).str.upper()
    frame["transaction_date"] = pd.to_datetime(frame["transaction_date"], errors="raise")
    frame["quantity"] = pd.to_numeric(frame["quantity"], errors="raise")
    frame["price"] = pd.to_numeric(frame["price"], errors="raise")
    if (frame[["quantity", "price"]] <= 0).any().any(): raise ValueError("Transaction quantity and price must be positive.")
    if not frame["transaction_type"].isin(["BUY", "SELL"]).all(): raise ValueError("Transaction type must be BUY or SELL.")
    frame = frame.sort_values(["transaction_date", "id"] if "id" in frame.columns else ["transaction_date"], kind="stable")
    states, realised_by_ticker, rows = {}, {}, []
    for row in frame.to_dict("records"):
        ticker = row["ticker"]
        state = states.setdefault(ticker, {"quantity": 0.0, "cost_basis": 0.0})
        qty, price, realised = float(row["quantity"]), float(row["price"]), 0.0
        if row["transaction_type"] == "BUY":
            state["cost_basis"] += qty * price; state["quantity"] += qty; cash_flow = -(qty * price)
        else:
            if qty > state["quantity"] + 1e-9: raise ValueError(f"{ticker}: cannot sell {qty:g}; only {state['quantity']:g} available.")
            avg = state["cost_basis"] / state["quantity"] if state["quantity"] else 0.0
            realised = qty * (price - avg); state["quantity"] -= qty; state["cost_basis"] -= qty * avg
            if abs(state["quantity"]) < 1e-9: state["quantity"], state["cost_basis"] = 0.0, 0.0
            cash_flow = qty * price
        realised_by_ticker[ticker] = realised_by_ticker.get(ticker, 0.0) + realised
        rows.append({**row, "cash_flow": cash_flow, "realised_pnl": realised, "remaining_quantity": state["quantity"]})
    positions = [{"ticker": t, "quantity": s["quantity"], "average_cost": s["cost_basis"] / s["quantity"] if s["quantity"] else 0.0, "cost_basis": s["cost_basis"], "realised_pnl": realised_by_ticker.get(t, 0.0)} for t, s in states.items()]
    return pd.DataFrame(positions), pd.DataFrame(rows)

def ledger_summary(transactions):
    positions, enriched = calculate_ledger(transactions)
    return {"transaction_count": int(len(enriched)), "open_positions": int((positions["quantity"] > 0).sum()) if not positions.empty else 0, "open_quantity": float(positions["quantity"].sum()) if not positions.empty else 0.0, "realised_pnl": float(enriched["realised_pnl"].sum()) if not enriched.empty else 0.0, "net_cash_flow": float(enriched["cash_flow"].sum()) if not enriched.empty else 0.0}