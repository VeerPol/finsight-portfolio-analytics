# FinSight – Investment Portfolio & Risk Analytics

<p align="center">
  <strong>A clean, local-first dashboard for tracking investments and understanding portfolio performance.</strong>
</p>

<p align="center">
  <img src="assets/screenshots/dashboard.svg" alt="FinSight dashboard preview" width="88%">
</p>

## About

FinSight is a finance + software engineering project that transforms a list of investment positions into a useful portfolio overview. It helps an individual investor track holdings, compare invested capital with current market value, review profit/loss, and understand asset and sector allocation.

The first release focuses on a dependable portfolio-tracking foundation: manual price updates, local SQLite storage, interactive charts, CSV import/export and automated tests. It is designed to grow in stages, from portfolio management into deeper investment and risk analytics.

> **Current release:** V1 – Portfolio tracking and descriptive analytics. Prices are entered manually; live market data and advanced risk metrics are not included yet.

## Screenshots

The images below are **illustrative interface previews** created for this repository. They are not captured screenshots from a running application.

| Dashboard | Portfolio management |
|---|---|
| ![Dashboard preview](assets/screenshots/dashboard.svg) | ![Portfolio preview](assets/screenshots/portfolio.svg) |

| Analytics | About and roadmap |
|---|---|
| ![Analytics preview](assets/screenshots/analytics.svg) | ![About preview](assets/screenshots/about.svg) |

## Features

- **Portfolio dashboard:** current value, invested amount, total P/L, return and holding count.
- **Position management:** add holdings, update manually entered market prices and delete positions.
- **Allocation analysis:** asset-type and sector exposure with interactive Plotly charts.
- **Performance view:** position-level profit/loss and percentage returns.
- **CSV workflow:** download a template, import positions and export portfolio data.
- **Local persistence:** SQLite database stored on the machine running the app.
- **Calculation tests:** pytest coverage for summary, position and allocation calculations.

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

1. Clone the repository:
   ```bash
   git clone https://github.com/VeerPol/finsight-portfolio-analytics.git
   cd finsight-portfolio-analytics
   ```

2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. Install dependencies and start the app:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

4. Open the local URL printed by Streamlit (usually http://localhost:8501).

## Sample data

Use **Load / reset sample portfolio** in the sidebar to populate the dashboard with illustrative Indian-market holdings. You can also import sample_data.csv from the Import & Export page.

All sample prices are fictional demonstration values and are not live quotes.

## Project structure

```text
finsight-portfolio-analytics/
├── app.py
├── portfolio_core.py
├── requirements.txt
├── sample_data.csv
├── tests/
│   └── test_portfolio_core.py
├── assets/
│   └── screenshots/
│       ├── dashboard.svg
│       ├── portfolio.svg
│       ├── analytics.svg
│       └── about.svg
└── .github/
    └── workflows/
        └── tests.yml
```

## Calculation methodology

- Invested value = quantity × average buy price
- Market value = quantity × current price
- Profit / loss = market value − invested value
- Return (%) = (profit / loss ÷ invested value) × 100
- Allocation weight (%) = category market value ÷ total portfolio market value × 100

This release does not account for dividends, brokerage, taxes, splits, deposits/withdrawals or realised gains from partial sales.

## Roadmap

| Version | Planned work | Status |
|---|---|---|
| V1 | Holdings CRUD, dashboard, allocation, CSV, local database and tests | **Current** |
| V2 | Transaction ledger, cash flows and realised/unrealised P&L | Planned |
| V3 | Volatility, Sharpe ratio, beta and maximum drawdown | Planned |
| V4 | Optional market-data provider and price refresh | Planned |
| V5 | Benchmark comparison, portfolio reports and PDF export | Planned |

## Privacy

The app creates a local SQLite database when first run. The database is excluded from Git by .gitignore. Keep personal investment information private and do not commit your local database.

## Disclaimer

FinSight is an educational software project for portfolio organisation and analysis. It is not investment advice, a recommendation to buy or sell securities, or a source of verified live market prices.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
