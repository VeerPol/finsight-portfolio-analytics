import sqlite3
from datetime import date
from pathlib import Path
import pandas as pd
import streamlit as st
from ledger_core import calculate_ledger, ledger_summary, validate_transaction

DB = Path(__file__).with_name('finsight.db')
st.set_page_config(page_title='FinSight | Transaction Ledger', page_icon='🧾', layout='wide')

def connect():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT NOT NULL, transaction_type TEXT NOT NULL, quantity REAL NOT NULL, price REAL NOT NULL, transaction_date TEXT NOT NULL, notes TEXT DEFAULT '')")
    conn.commit()
    return conn

def load():
    with connect() as conn:
        return pd.read_sql_query('SELECT * FROM transactions ORDER BY transaction_date, id', conn)

st.title('FinSight | Transaction Ledger')
st.caption('V2 · Record buys and sells, monitor realised profit/loss and portfolio cash flows.')
st.info('Weighted-average cost method. This ledger is separate from V1 holdings and does not automatically reconcile their quantities.')
data = load()
with st.form('transaction_form', clear_on_submit=True):
    a, b, c = st.columns(3)
    ticker = a.text_input('Ticker / Symbol', placeholder='INFY')
    side = b.selectbox('Transaction', ['BUY', 'SELL'])
    trade_date = c.date_input('Trade date', value=date.today())
    d, e, f = st.columns(3)
    qty = d.number_input('Quantity', min_value=0.0, value=1.0)
    price = e.number_input('Execution price (₹)', min_value=0.0, value=100.0)
    notes = f.text_input('Notes (optional)')
    submitted = st.form_submit_button('Save transaction', type='primary')
if submitted:
    try:
        item = {'ticker':ticker, 'transaction_type':side, 'quantity':qty, 'price':price, 'transaction_date':trade_date, 'notes':notes}
        validate_transaction(item)
        candidate = pd.concat([data, pd.DataFrame([{**item, 'ticker':ticker.upper(), 'transaction_date':str(trade_date)}])], ignore_index=True)
        calculate_ledger(candidate)
        with connect() as conn:
            conn.execute('INSERT INTO transactions (ticker, transaction_type, quantity, price, transaction_date, notes) VALUES (?, ?, ?, ?, ?, ?)', (ticker.strip().upper(), side, qty, price, str(trade_date), notes))
        st.success('Transaction saved.'); st.rerun()
    except (ValueError, KeyError) as exc:
        st.error(str(exc))

data = load()
if data.empty:
    st.warning('No transactions yet. Record a BUY before adding a SELL.')
else:
    positions, enriched = calculate_ledger(data)
    summary = ledger_summary(data)
    a, b, c, d = st.columns(4)
    a.metric('Realised P/L', f"₹{summary['realised_pnl']:,.2f}")
    b.metric('Net cash flow', f"₹{summary['net_cash_flow']:,.2f}")
    c.metric('Open positions', summary['open_positions'])
    d.metric('Transactions', summary['transaction_count'])
    st.subheader('Open positions'); st.dataframe(positions, use_container_width=True, hide_index=True)
    st.subheader('Transaction activity'); st.dataframe(enriched, use_container_width=True, hide_index=True)
    st.download_button('Export transaction ledger', data.to_csv(index=False).encode(), 'finsight_transactions.csv', 'text/csv')
st.caption('Educational calculation only. Fees, taxes, dividends and corporate actions are excluded.')