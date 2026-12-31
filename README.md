# FinSight – Investment Portfolio & Risk Analytics

<p align="center"><strong>A local-first investment portfolio dashboard with a growing transaction and risk analytics toolkit.</strong></p>

<p align="center"><img src="assets/screenshots/dashboard.svg" alt="FinSight dashboard preview" width="88%"></p>

## About

FinSight is a finance and software engineering project that turns investment positions and trade records into a structured portfolio workspace. It helps users review holdings, invested capital, market value, profit/loss, allocation and transaction activity.

**Current release: V2 — Transaction Ledger.** V1 introduced portfolio tracking, manual price updates, SQLite storage, interactive charts and CSV workflows. V2 adds a transaction ledger with weighted-average cost calculations, realised P/L, remaining cost basis and cash-flow tracking.

## Screenshots

The repository contains illustrative interface previews, not screenshots captured from a running application. Sample figures are fictional.

| Portfolio dashboard | Transaction ledger (V2) |
|---|---|
| ![Dashboard preview](assets/screenshots/dashboard.svg) | ![Transaction ledger preview](assets/screenshots/transaction-ledger.svg) |

| Portfolio management | Analytics |
|---|---|
| ![Portfolio preview](assets/screenshots/portfolio.svg) | ![Analytics preview](assets/screenshots/analytics.svg) |

## Features

- Portfolio dashboard with current value, invested amount, total P/L, return and holding count.
- Add, update and delete investment positions.
- Asset-type and sector allocation charts.
- CSV import and export for holdings.
- **V2 transaction ledger:** record BUY and SELL trades with date, quantity and execution price.
- Weighted-average purchase cost and realised profit/loss calculations.
- Remaining position quantity and cost-basis tracking.
- Transaction cash-flow and net cash-flow summaries.
- Validation that prevents selling more units than the recorded position.
- CSV export for transaction history.
- Local SQLite persistence and pytest calculation tests.

## Technology

| Layer | Tools |
|---|---|
| Application | Python, Streamlit |
| Data processing | Pandas |
| Visualisation | Plotly |
| Local database | SQLite |
| Testing | Pytest |
| Automation | GitHub Actions |

## Run locally

Clone and install:

~~~bash
git clone https://github.com/VeerPol/finsight-portfolio-analytics.git
cd finsight-portfolio-analytics
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
~~~

Start the original portfolio dashboard:

~~~bash
streamlit run app.py
~~~

Start the V2 transaction ledger in a separate Streamlit session:

~~~bash
streamlit run ledger_app.py
~~~

## Calculation methodology

V1 holdings calculations:
- Invested value = quantity × average buy price.
- Market value = quantity × current price.
- Unrealised P/L = market value − invested value.

V2 transaction calculations use the weighted-average cost method:
- Average cost = remaining purchase cost basis ÷ remaining quantity.
- Realised P/L on sale = sold quantity × (sale price − average cost before sale).
- BUY cash flow is negative; SELL cash flow is positive.

## Project structure

~~~text
finsight-portfolio-analytics/
├── app.py
├── portfolio_core.py
├── ledger_app.py
├── ledger_core.py
├── V2_RELEASE_NOTES.md
├── requirements.txt
├── tests/
│   ├── test_portfolio_core.py
│   └── test_ledger_core.py
└── assets/screenshots/
    ├── dashboard.svg
    ├── portfolio.svg
    ├── analytics.svg
    ├── about.svg
    └── transaction-ledger.svg
~~~

## Roadmap

| Version | Planned capability | Status |
|---|---|---|
| V1 | Holdings, dashboard, allocation, CSV, local database and tests | Complete |
| V2 | Transaction ledger, weighted-average cost, cash flows and realised P/L | **Current** |
| V3 | Historical returns, volatility, Sharpe ratio, beta and maximum drawdown | Planned |
| V4 | Optional market-data provider and price refresh | Planned |
| V5 | Benchmark comparison, portfolio reports and PDF export | Planned |

## Limitations and privacy

The V2 ledger is stored in a separate transactions table in finsight.db and does not yet reconcile automatically with V1 holdings. Fees, taxes, dividends, corporate actions and foreign-exchange effects are not included. Prices are manually entered; there is no live market-data feed. The local database is excluded from Git — never commit personal investment records.

## Disclaimer

FinSight is an educational software project, not investment advice or a recommendation to buy or sell securities. All sample data is fictional.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).