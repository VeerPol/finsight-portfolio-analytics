from datetime import date
from pathlib import Path
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

from portfolio_core import REQUIRED_COLUMNS, allocation_by, enrich_holdings, portfolio_summary, validate_holding

DB = Path(__file__).with_name("finsight.db")
st.set_page_config(page_title="FinSight | Portfolio Analytics", page_icon="📈", layout="wide")


def db():
    conn = sqlite3.connect(DB, check_same_thread=False)
    conn.execute("""CREATE TABLE IF NOT EXISTS holdings (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT NOT NULL,
        asset_name TEXT NOT NULL, asset_type TEXT NOT NULL, sector TEXT NOT NULL,
        quantity REAL NOT NULL, avg_buy_price REAL NOT NULL, current_price REAL NOT NULL,
        purchase_date TEXT NOT NULL, notes TEXT DEFAULT '')""")
    conn.commit()
    return conn


def load():
    with db() as conn:
        frame = pd.read_sql_query("SELECT * FROM holdings ORDER BY ticker", conn)
    return frame


def add(item):
    validate_holding(item)
    with db() as conn:
        conn.execute("""INSERT INTO holdings
        (ticker,asset_name,asset_type,sector,quantity,avg_buy_price,current_price,purchase_date,notes)
        VALUES (?,?,?,?,?,?,?,?,?)""",
        (item["ticker"].strip().upper(), item["asset_name"].strip(), item["asset_type"],
         item["sector"], float(item["quantity"]), float(item["avg_buy_price"]),
         float(item["current_price"]), str(item["purchase_date"]), item.get("notes", "")))


def money(value):
    return f"₹{value:,.2f}"


def metric(label, value, caption=""):
    st.markdown(f'<div style="border:1px solid #e5eaf0;border-radius:13px;padding:16px 18px;min-height:105px;background:#fff"><div style="font-size:13px;color:#718096">{label}</div><div style="font-size:25px;font-weight:650;color:#17243a;margin:5px 0">{value}</div><div style="font-size:12px;color:#718096">{caption}</div></div>', unsafe_allow_html=True)


def demo():
    if not load().empty:
        return
    rows = [
        ("RELIANCE","Reliance Industries","Equity","Energy",12,2450,2890,"2026-01-12"),
        ("TCS","Tata Consultancy Services","Equity","Information Technology",8,3620,3415,"2026-02-03"),
        ("INFY","Infosys","Equity","Information Technology",15,1480,1625,"2026-02-18"),
        ("HDFCBANK","HDFC Bank","Equity","Financials",20,1580,1710,"2026-03-04"),
        ("GOLDBEES","Nippon India ETF Gold BeES","ETF","Commodities",40,62,68.5,"2026-03-21"),
        ("ITBEES","Nippon India ETF Nifty IT","ETF","Information Technology",25,39,43.2,"2026-04-02"),
    ]
    for t,n,k,s,q,b,p,d in rows:
        add({"ticker":t,"asset_name":n,"asset_type":k,"sector":s,"quantity":q,
             "avg_buy_price":b,"current_price":p,"purchase_date":d,"notes":"Sample data"})


def dashboard(data):
    st.markdown("# FinSight")
    st.caption("Investment Portfolio & Risk Analytics  /  Track your holdings. Understand your allocation.")
    summary = portfolio_summary(data)
    cols = st.columns(4)
    values = [
        ("Current value", money(summary["market_value"]), "Based on entered prices"),
        ("Invested amount", money(summary["invested_value"]), "Total purchase cost"),
        ("Profit / loss", f'{summary["profit_loss"]:+,.2f} ₹', f'{summary["return_pct"]:+.2f}% overall return'),
        ("Active holdings", str(summary["holdings_count"]), "Portfolio positions"),
    ]
    for col, (label,value,note) in zip(cols,values):
        with col:
            metric(label,value,note)
    if data.empty:
        st.info("Your portfolio is empty. Add a position from Manage Portfolio, or load the sample portfolio in the sidebar.")
        return
    enriched = enrich_holdings(data)
    left,right = st.columns(2)
    with left:
        st.subheader("Portfolio value by holding")
        fig = px.bar(enriched.sort_values("market_value"),x="market_value",y="ticker",orientation="h",
                     color="profit_loss",color_continuous_scale="RdYlGn",
                     labels={"market_value":"Market value (₹)","ticker":"Ticker","profit_loss":"P/L (₹)"})
        fig.update_layout(height=340,margin=dict(l=5,r=5,t=10,b=5),plot_bgcolor="white")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.subheader("Asset allocation")
        alloc = allocation_by(data,"asset_type")
        fig = px.pie(alloc,names="asset_type",values="market_value",hole=.62)
        fig.update_traces(textposition="inside",textinfo="percent")
        fig.update_layout(height=340,margin=dict(l=5,r=5,t=10,b=5))
        st.plotly_chart(fig,use_container_width=True)
    st.subheader("Largest positions")
    view = enriched.nlargest(5,"market_value")[["ticker","asset_name","quantity","current_price","market_value","profit_loss","return_pct"]]
    st.dataframe(view.rename(columns={"ticker":"Ticker","asset_name":"Asset","quantity":"Quantity",
        "current_price":"Price (₹)","market_value":"Value (₹)","profit_loss":"P/L (₹)","return_pct":"Return (%)"}),
        use_container_width=True,hide_index=True)


def manage(data):
    st.title("Manage Portfolio")
    with st.expander("＋ Add a holding",expanded=data.empty):
        with st.form("add_form",clear_on_submit=True):
            a,b,c = st.columns(3)
            ticker = a.text_input("Ticker / Symbol",placeholder="INFY")
            name = b.text_input("Asset name",placeholder="Infosys")
            kind = c.selectbox("Asset type",["Equity","ETF","Mutual Fund","Bond","Crypto","Other"])
            d,e,f = st.columns(3)
            sector = d.selectbox("Sector / Category",["Information Technology","Financials","Energy","Healthcare","Consumer","Industrials","Commodities","Government","Other"])
            qty = e.number_input("Quantity",min_value=0.0,value=1.0)
            buy = f.number_input("Average buy price (₹)",min_value=0.0,value=100.0)
            g,h = st.columns(2)
            price = g.number_input("Current price (₹)",min_value=0.0,value=100.0)
            bought = h.date_input("Purchase date",value=date.today())
            notes = st.text_input("Notes (optional)")
            submit = st.form_submit_button("Add to portfolio",type="primary")
            if submit:
                try:
                    add({"ticker":ticker,"asset_name":name,"asset_type":kind,"sector":sector,
                         "quantity":qty,"avg_buy_price":buy,"current_price":price,
                         "purchase_date":bought,"notes":notes})
                    st.success(f"{ticker.upper()} added.")
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    data = load()
    if data.empty:
        st.info("No holdings yet.")
        return
    enriched = enrich_holdings(data)
    st.subheader("Current holdings")
    st.dataframe(enriched[["id","ticker","asset_name","asset_type","quantity","avg_buy_price",
        "current_price","market_value","profit_loss","return_pct"]].rename(columns={
        "id":"ID","ticker":"Ticker","asset_name":"Asset","asset_type":"Type","quantity":"Quantity",
        "avg_buy_price":"Buy price (₹)","current_price":"Current price (₹)",
        "market_value":"Market value (₹)","profit_loss":"P/L (₹)","return_pct":"Return (%)"}),
        use_container_width=True,hide_index=True)
    choices = {f'{r.ticker} — {r.asset_name} (ID {r.id})':int(r.id) for r in data.itertuples()}
    st.subheader("Update current price")
    with st.form("price_form"):
        chosen = st.selectbox("Holding",list(choices))
        new_price = st.number_input("New price (₹)",min_value=0.01,value=100.0)
        update = st.form_submit_button("Save price")
        if update:
            with db() as conn:
                conn.execute("UPDATE holdings SET current_price=? WHERE id=?",(new_price,choices[chosen]))
            st.success("Price updated.")
            st.rerun()
    with st.expander("Delete a holding"):
        chosen_delete = st.selectbox("Select position",list(choices),key="delete_position")
        if st.button("Delete selected position"):
            with db() as conn:
                conn.execute("DELETE FROM holdings WHERE id=?",(choices[chosen_delete],))
            st.success("Position deleted.")
            st.rerun()


def analytics(data):
    st.title("Analytics")
    st.caption("Explore sector exposure and position-level performance.")
    if data.empty:
        st.info("Add holdings to view analytics.")
        return
    enriched = enrich_holdings(data)
    a,b = st.columns(2)
    with a:
        st.subheader("Sector allocation")
        sector = allocation_by(data,"sector")
        fig = px.bar(sector,x="sector",y="market_value",color="sector",
                     labels={"sector":"Sector","market_value":"Market value (₹)"})
        fig.update_layout(showlegend=False,height=350)
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.subheader("Return by holding")
        fig = px.bar(enriched.sort_values("return_pct"),x="return_pct",y="ticker",orientation="h",
                     color="return_pct",color_continuous_scale="RdYlGn",
                     labels={"return_pct":"Return (%)","ticker":"Ticker"})
        fig.update_layout(height=350)
        st.plotly_chart(fig,use_container_width=True)
    st.subheader("Allocation breakdown")
    st.dataframe(sector.rename(columns={"sector":"Sector","market_value":"Market value (₹)",
        "weight_pct":"Portfolio weight (%)"}),use_container_width=True,hide_index=True)
    st.info("Calculations exclude dividends, fees, taxes and cash flows. Historical time-series risk metrics are planned for a later release.")


def data_tools(data):
    st.title("Import & Export")
    st.caption("Move your portfolio data in and out with CSV files.")
    template = pd.DataFrame([{"ticker":"INFY","asset_name":"Infosys","asset_type":"Equity",
        "sector":"Information Technology","quantity":5,"avg_buy_price":1500,"current_price":1600,
        "purchase_date":"2026-01-15","notes":"Example row"}])
    st.download_button("Download CSV template",template.to_csv(index=False).encode(),
                       "finsight_template.csv","text/csv")
    if not data.empty:
        st.download_button("Export all holdings",data.drop(columns=["id"]).to_csv(index=False).encode(),
                           "finsight_holdings.csv","text/csv",type="primary")
    uploaded = st.file_uploader("Import holdings",type=["csv"])
    if uploaded and st.button("Import CSV"):
        try:
            frame = pd.read_csv(uploaded)
            missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
            if missing:
                raise ValueError("Missing columns: "+", ".join(missing))
            for _,row in frame.iterrows():
                add({**{c:row[c] for c in REQUIRED_COLUMNS},
                     "purchase_date":row.get("purchase_date",date.today().isoformat()),
                     "notes":row.get("notes","")})
            st.success(f"Imported {len(frame)} positions.")
            st.rerun()
        except (ValueError,KeyError,pd.errors.ParserError) as exc:
            st.error(f"Import failed: {exc}")
    st.caption("Imports append to the existing portfolio. Review your CSV first to avoid duplicates.")


def about():
    st.title("About FinSight")
    st.markdown("""
**FinSight – Investment Portfolio & Risk Analytics** is a personal finance technology project that converts a list of investment positions into a clear portfolio dashboard.

### What V1 includes
- Portfolio dashboard with current value, invested capital, P/L and return.
- Add, update and delete investment positions.
- Asset-type and sector allocation charts.
- Position-level performance calculations.
- CSV template, import and export.
- Local SQLite persistence.

### Technology
Python · Streamlit · Pandas · Plotly · SQLite · Pytest

### Calculation methodology
- Invested value = quantity × average buy price
- Market value = quantity × current price
- Profit/loss = market value − invested value
- Return (%) = profit/loss ÷ invested value × 100
- Allocation weight = category market value ÷ total market value × 100

### Privacy
Portfolio records are stored in a local SQLite database named finsight.db. The database is excluded from Git. Do not upload personal financial information to a public repository.

### Roadmap
| Version | Planned capability | Status |
|---|---|---|
| V1 | Portfolio tracking, charts, CSV and local storage | **Current** |
| V2 | Transaction ledger, cash flows and realised P/L | Planned |
| V3 | Volatility, Sharpe ratio and maximum drawdown | Planned |
| V4 | Optional market-data integration and price refresh | Planned |
| V5 | Benchmark comparison and downloadable reports | Planned |

FinSight is an educational portfolio-tracking project, not investment advice or a live market-data service.
""")


with st.sidebar:
    st.markdown("## FinSight")
    st.caption("Portfolio workspace")
    page = st.radio("Navigate",["Dashboard","Manage Portfolio","Analytics","Import & Export","About"])
    st.divider()
    if st.button("Load / reset sample portfolio",use_container_width=True):
        with db() as conn:
            conn.execute("DELETE FROM holdings")
        demo()
        st.rerun()
    st.caption("Sample values are illustrative, not live quotes.")

data = load()
if page == "Dashboard":
    dashboard(data)
elif page == "Manage Portfolio":
    manage(data)
elif page == "Analytics":
    analytics(data)
elif page == "Import & Export":
    data_tools(data)
else:
    about()
