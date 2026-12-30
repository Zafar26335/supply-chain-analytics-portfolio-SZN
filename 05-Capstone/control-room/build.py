"""Build the offline control room using the digital twin's published calculation functions."""
from pathlib import Path
import json
import csv

root = Path(__file__).resolve().parent
capstone = root.parent
model = (capstone / "models/dashboard_template.html").read_text()
functions = model[model.index("function risk(p)"):model.index("function table(headers")]
lanes = model[model.index("function laneCalc(s)"):model.index("function network(s)")]
data = json.loads((capstone / "data/payload.json").read_text())
# The tower only needs delivery history at supplier/plant grain.
history = {}
for po in data["closed"]:
    row = history.setdefault((po["plant"],po["supplier"]), [0,0])
    row[0] += 1
    row[1] += po["late"]
data["history"] = [dict(plant=p,supplier=s,orders=v[0],late=v[1]) for (p,s),v in history.items()]
data["closed"] = []
network = capstone.parent / "03-Network-Sourcing/01_Data"
with (network / "nodes.csv").open() as stream:
    zones = {r["node"]: r["name"] for r in csv.DictReader(stream)}
with (network / "zone_coverage.csv").open() as stream:
    data["outage"] = [
        {"zone": zones[r["zone"]], "demand": float(r["demand_t"]), "short": float(r["unserved_t"])}
        for r in csv.DictReader(stream)
        if r["scenario"] == "Karachi outage" and r["plan"] == "MILP" and float(r["unserved_t"]) > 0.01
    ]
template = (root / "view.html.in").read_text()
output = template.replace("/*DATA*/",json.dumps(data,separators=(",",":"),allow_nan=False)).replace("/*MODEL*/", functions+"\n"+lanes)
(root / "index.html").write_text(output)
