import pandas as pd,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def load(k):return pd.read_csv(R/'01_Data'/f'{k}.csv')
f=load('p2p_po_line_fact')
t={'Monthly':f.groupby('month',as_index=False).agg(committed=('committed','sum'),net_invoices=('invoiced_net','sum'),net_credits=('credit_net','sum'),paid_gross=('paid_gross','sum'),overdue=('overdue_gross','sum'),leakage=('leakage','sum'),eligible=('eligible','sum'),on_time_full=('otif','sum'),quality_cases=('ncr','sum'),exception_invoices=('mismatches','sum'),negotiated=('negotiated_savings','sum'),realised=('realised_savings','sum')),
'Scenarios':load('scenario_results'),'Supplier Scores':load('supplier_scorecard'),'Exceptions':load('three_way_match_exceptions'),'Quality Cases':load('ncr_cases'),'BOM Demand':load('requirements_bridge'),'PO Line Audit':f[['po_line','item','supplier','qty','price','discount','committed','invoiced_net','credit_net','paid_gross','overdue_gross','received','accepted','rejected']],'Validation':pd.read_csv(R/'04_Reports/validation.csv')}
print(json.dumps({k:[list(v.columns),*json.loads(v.to_json(orient='values',double_precision=12))] for k,v in t.items()}))
