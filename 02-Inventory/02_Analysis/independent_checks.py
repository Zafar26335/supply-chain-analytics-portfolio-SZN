"""Recalculate three representative metrics from raw exports with standard Python."""
from pathlib import Path
import csv, math, statistics

ROOT=Path(__file__).resolve().parents[1]
def rows(name):
    with (ROOT/"01_Data"/(name+".csv")).open() as stream:
        return list(csv.DictReader(stream))
key="OPC50|D01"
observed=[int(x["gross_demand"]) for x in rows("demand_daily") if x["series"]==key and x["date"]<"2025-10-01"]
lead=[int(float(x["actual_lead_days"])) for x in rows("replenishment_orders") if x["series"]==key and x["actual_receipt_date"] and x["actual_receipt_date"]<"2025-10-01"]
policy=next(x for x in rows("costs_and_policy") if x["series"]==key)
target=next(x for x in rows("policy_parameters") if x["series"]==key)
d,sd,l,sl=statistics.mean(observed),statistics.stdev(observed),statistics.mean(lead),statistics.stdev(lead)
dlt_sd=math.sqrt(l*sd**2+d**2*sl**2)
ss=statistics.NormalDist().inv_cdf(.95)*dlt_sd
h=float(policy["unit"])*(float(policy["storage_rate"])+float(policy["hold_rate"]))
checks=[
 ("Safety stock","1.644853627 × SQRT(mean_LT × sample_SD_demand² + mean_demand² × sample_SD_LT²)",ss,float(target["safety_stock"])),
 ("Unconstrained reorder point","Mean demand × mean lead time + independently calculated safety stock",d*l+ss,float(target["raw_rop"])),
 ("EOQ","SQRT(2 × 365 × mean demand × order cost / annual holding per unit)",math.sqrt(2*365*d*float(policy["order_cost"])/h),float(target["eoq"])),
]
lines=["# Independent recomputation · OPC50 at D01","",
       f"Raw training observations: {len(observed)} demand days and {len(lead)} fully received orders.",
       f"Demand mean {d:.6f} bags/day, sample SD {sd:.6f}. Lead-time mean {l:.6f} days, sample SD {sl:.6f}. Annual holding cost PKR {h:.2f}/bag.","",
       "| KPI | Calculation | Recomputed | Model | Result |","|---|---|---:|---:|---|"]
for name,formula,value,expected in checks:
    assert math.isclose(value,expected,rel_tol=1e-12)
    lines.append(f"| {name} | {formula} | {value:,.6f} | {expected:,.6f} | PASS |")
lines+=["","This is an independent computational method using raw CSVs and Python standard-library statistics. The student should be able to explain the inputs and reproduce the cells."]
(ROOT/"04_Reports"/"Independent_Checks.md").write_text("\n".join(lines)+"\n")
