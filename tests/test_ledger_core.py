import pandas as pd
import pytest
from ledger_core import calculate_ledger, ledger_summary

def frame(rows):
    return pd.DataFrame(rows, columns=['ticker','transaction_type','quantity','price','transaction_date'])

def test_weighted_average_realised_profit():
    data = frame([('ABC','BUY',10,100,'2026-01-01'),('ABC','BUY',10,120,'2026-01-02'),('ABC','SELL',5,150,'2026-01-03')])
    positions, ledger = calculate_ledger(data)
    assert positions.loc[0, 'quantity'] == 15
    assert positions.loc[0, 'average_cost'] == pytest.approx(110)
    assert ledger.iloc[-1]['realised_pnl'] == pytest.approx(200)

def test_full_sale_closes_position():
    data = frame([('ABC','BUY',4,50,'2026-01-01'),('ABC','SELL',4,65,'2026-01-02')])
    positions, _ = calculate_ledger(data)
    assert positions.loc[0, 'quantity'] == 0
    assert positions.loc[0, 'cost_basis'] == 0

def test_overselling_is_rejected():
    data = frame([('ABC','BUY',2,100,'2026-01-01'),('ABC','SELL',3,110,'2026-01-02')])
    with pytest.raises(ValueError, match='cannot sell'): calculate_ledger(data)

def test_cash_flow_and_realised_pnl():
    data = frame([('ABC','BUY',2,100,'2026-01-01'),('ABC','SELL',1,130,'2026-01-02')])
    result = ledger_summary(data)
    assert result['realised_pnl'] == pytest.approx(30)
    assert result['net_cash_flow'] == pytest.approx(-70)
    assert result['open_positions'] == 1