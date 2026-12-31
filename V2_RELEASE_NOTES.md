# FinSight V2 — Transaction Ledger

V2 adds a transaction ledger alongside the V1 portfolio tracker.

## Features
- Record BUY and SELL transactions with ticker, quantity, execution price, date and notes.
- Calculate realised profit/loss using the weighted-average cost method.
- Track remaining quantity and average purchase cost by ticker.
- Calculate transaction cash flows and net cash flow.
- Reject sales that exceed the available position.
- Export transaction history to CSV.
- Automated tests for weighted-average cost, realised P/L, overselling and cash flow.

## Run
~~~bash
pip install -r requirements.txt
streamlit run ledger_app.py
~~~

The ledger stores transactions in a separate table in the local finsight.db database. It does not automatically reconcile transaction quantities with the V1 holdings table yet.

## Methodology
- Average cost = remaining purchase cost basis / remaining quantity.
- Realised P/L = sold quantity x (sale price - average cost before sale).
- BUY cash flow is negative; SELL cash flow is positive.
- Fees, taxes, dividends, corporate actions and FX effects are excluded.

## Roadmap
- V3: historical returns, volatility, Sharpe ratio and maximum drawdown.
- V4: optional market-data integration and price refresh.
- V5: benchmark comparison and downloadable reports.