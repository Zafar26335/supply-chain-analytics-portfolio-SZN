from pathlib import Path
import json
import pandas as pd
root=Path(__file__).resolve().parents[1]
d=root/"01_Data"
read=lambda name:pd.read_csv(d/f"{name}.csv")
t={name:read(file) for name,file in {"Position":"position_snapshot","Scenarios":"scenario_results","Monthly":"monthly_dashboard","Supplier":"suppliers_and_lead_times","Plant Risk":"production_material_risk"}.items()}
p=read("policy_parameters").merge(read("costs_and_policy"),on="series")
t["Policy Build"]=p[["series","mean_daily","sd_daily","actual_lead_mean","actual_lead_sd","service_target","z","unit","hold_rate","storage_rate","order_cost","moq","multiple","capacity","current_rop","lot_x","rop","method","raw_rop","eoq","safety_stock"]]
t["Policy Build"].columns=["Series","Demand mean","Demand sample SD","Lead mean","Lead sample SD","Service target","Z","Unit cost PKR","Holding rate","Storage rate","Order cost PKR","MOQ","Multiple","Capacity","Current ROP","Python lot","Python ROP","Method","Python raw ROP","Python EOQ","Python safety stock"]
t["Demand sample"]=read("demand_daily").query('series=="OPC50|D01"')
t["Orders sample"]=read("replenishment_orders").query('series=="OPC50|D01"')
t["Validation"]=pd.read_csv(root/"04_Reports/validation_checks.csv")
for f in sorted((root/"00_BOM").glob("*.csv")):
    t["BOM "+f.stem[:26]]=pd.read_csv(f,dtype={"version":str})
def block(frame):
    values=json.loads(frame.to_json(orient="values",double_precision=13))
    return [list(frame.columns),*values]
print(json.dumps({name:block(frame) for name,frame in t.items()}))
