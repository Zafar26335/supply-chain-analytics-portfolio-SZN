from pathlib import Path
import json
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parents[1]
load=lambda name:pd.read_csv(root/"01_Data"/(name+".csv"))
t={k:load(v) for k,v in {"Plans":"plan_summary","Flows":"plan_flows","Capacity":"utilisation","Zone Coverage":"zone_coverage","Demand":"demand_monthly","Lanes":"lanes_and_distances","Freight Rates":"freight_rates","DC Costs":"dc_costs","Inventory Link":"inventory_params","Supply":"supply","History by Lane":"dashboard_shipments"}.items()}
ship=load("shipments")
cols=["shipments","bags","tonnes","freight_pkr","tonne_km"]
def totals(d):
    return np.array([len(d),*(d[c].sum() for c in cols[1:])])
joined=ship.merge(t["Lanes"][["lane","road_km","mode"]],on="lane",how="left",validate="many_to_one").merge(t["Freight Rates"],on="lane",how="left",validate="many_to_one",suffixes=("","_rate"))
joined=joined.merge(t["Demand"][["month","zone","sku","gross_t","event_flag"]],on=["month","zone","sku"],how="left",validate="many_to_one")
joined=joined.merge(t["Supply"],left_on="origin",right_on="plant",how="left",validate="many_to_one")
joined=joined.merge(t["DC Costs"],on="dc",how="left",validate="many_to_one",suffixes=("","_dc"))
assert not joined[["mode","gross_t","dispatch_cap_t","truck_payload_t"]].isna().any().any()
assert not joined.loc[joined.dc.notna(),"fixed_monthly_pkr"].isna().any()
assert np.allclose(totals(ship),totals(joined))
t["Joined Sample"]=joined[["shipment_id","month","zone","lane","origin","dc","tonnes","freight_pkr","road_km","mode","gross_t","event_flag","dispatch_cap_t","fixed_monthly_pkr"]].head(1000)
t["Join Audit"]=pd.DataFrame({"Measure":cols,"Source before":totals(ship),"After dimension joins":totals(joined)})
t["Checks"]=pd.read_csv(root/"04_Reports/validation.csv")
print(json.dumps({k:[list(v.columns),*json.loads(v.to_json(orient="values",double_precision=12))] for k,v in t.items()}))
