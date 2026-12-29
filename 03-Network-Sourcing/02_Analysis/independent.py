from pathlib import Path
import csv
from math import isclose
root=Path(__file__).resolve().parents[1]
def get(name):
    with (root/"01_Data"/(name+".csv")).open() as f:return list(csv.DictReader(f))
s=next(x for x in get("plan_summary") if x["scenario"]=="Base" and x["plan"]=="MILP")
cost=0
for x in get("plan_flows"):
    if x["scenario"]=="Base" and x["plan"]=="MILP":
        cost+=sum(float(x[k]) for k in ["production_pkr","freight_pkr","handling_pkr","dc_holding_pkr"])
cost+=sum(float(s[k]) for k in ["fixed_pkr","dealer_holding_pkr","monthly_capex_pkr","shortage_pkr"])
assert isclose(cost,float(s["total_pkr"]),abs_tol=.01)
sh=get("shipments")
bag_count=sum(int(x["bags"]) for x in sh)
assert isclose(bag_count/20,sum(float(x["tonnes"]) for x in sh),abs_tol=.0001)
completed=[x for x in sh if x["delivered"]]
otif=sum(x["delivered"]<=x["promised"] and float(x["damage_bags"])==0 for x in completed)
assert otif==sum(int(float(x["otif"])) for x in completed)
# Small instance: A capacity 100, B capacity 50, X demand 80 and Y demand 70.
# Both plants must saturate. Set t = A→X. Then A→Y = 100−t, B→X = 80−t, B→Y = t−30.
# Cost = 10t + 20(100−t) + 18(80−t) + 12(t−30) = 3080−16t, 30≤t≤80.
small=min((10*t+20*(100-t)+18*(80-t)+12*(t-30),t) for t in range(30,81))
assert small==(1800,80)
(root/"04_Reports/Independent_Checks.md").write_text(f"""# Independent checks

1. **Transportation instance.** Supply A = 100 t, B = 50 t. Demand X = 80 t, Y = 70 t. Unit costs A→X 10, A→Y 20, B→X 18, B→Y 12. Let A→X = t. The other cells are 100−t, 80−t and t−30. The feasible interval is 30≤t≤80. Total cost is 3,080−16t, so choose t=80. Flows are 80, 20, 0, 50 t and cost is PKR {small[0]:,}. An independent enumeration over integer feasible values matches the continuous endpoint.
2. **Pack conversion.** {bag_count:,} synthetic 50 kg bags ÷ 20 = {bag_count/20:,.2f} tonnes, reconciled to independently summed shipment-header tonnes.
3. **Base MILP cost.** Sum all four route cost columns across active base MILP routes, then add DC fixed, monthly capex equivalent, dealer holding and shortage exposure once. Reproduced PKR {cost:,.2f} to within one paisa.
4. **Historical OTIF.** {otif:,}/{len(completed):,} completed consignments met the promise with zero damaged bags, independently evaluated from the dates and damage fields.

CBC feasibility checks use a 0.0001 numerical tolerance in tonnes or equivalent trips. These are computational checks from exported source records. The workbook includes the small case as an auditable Excel formula example.
""")
