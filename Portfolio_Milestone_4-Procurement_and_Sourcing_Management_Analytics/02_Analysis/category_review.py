from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parents[1]
data=root/'01_Data'
f=pd.read_csv(data/'p2p_po_line_fact.csv')
q=f.groupby(['item','supplier','uom']).agg(ordered_units=('qty','sum'),received_units=('received','sum'),accepted_units=('accepted','sum'),rejected_units=('rejected','sum'),pending_units=('pending','sum'),ppv_pkr=('ppv','sum'),mean_pr_po_days=('pr_to_po_days','mean'),mean_rfq_days=('rfq_days','mean'),mean_bids=('bids','mean'),contract_share=('on_contract','mean'),mean_actual_lead=('lead_days','mean'),sample_lead_variance_days_squared=('lead_days','var'),mean_late_days=('lead_variance_days','mean'))
q['acceptance_rate']=q.accepted_units/q.received_units
q.to_csv(data/'category_supplier_analysis.csv')
n=pd.read_csv(data/'ncr_cases.csv').groupby('supplier').agg(cases=('ncr','count'),closed_cases=('closed','count'),mean_resolution_days=('resolution_days','mean'))
n['open_cases']=n.cases-n.closed_cases
n.to_csv(data/'quality_recovery.csv')
