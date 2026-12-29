"""Lucky Cement, MGT-353 Milestone 3. Deterministic synthetic data and network models."""
from pathlib import Path
import itertools, math
from collections import defaultdict
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"01_Data"
DATA.mkdir(exist_ok=True)
rng=np.random.default_rng(42)
try:
    import pulp
except ImportError:
    pulp=None

def write(name, data, tag="DERIVED"):
    df=data if isinstance(data,pd.DataFrame) else pd.DataFrame(data)
    if "provenance" not in df: df=df.assign(provenance=tag)
    df.to_csv(DATA/f"{name}.csv",index=False)
    return df

def rows(path): return pd.read_csv(path)

sku=rows(ROOT/"00_BOM/product_master.csv").iloc[0]
assert sku.sku=="OPC50" and sku.bags_per_metric_tonne*sku.net_kg_per_bag==1000
assert rows(ROOT/"00_BOM/bom_header.csv").approval_status.str.startswith("Approved").all()
bom=rows(ROOT/"00_BOM/bom_lines.csv").set_index("component_id")
kg_per_bag=sku.net_kg_per_bag
clinker_t_per_t=bom.loc["CLINKER","gross_usage"]/kg_per_bag
bags_per_t=int(sku.bags_per_metric_tonne)
nodes=[]
def node(code,name,kind,lat,lon,capacity,status):
    nodes.append(dict(node=code,name=name,kind=kind,lat=lat,lon=lon,monthly_capacity_t=capacity,status=status,
                      provenance="REAL site identity; ASSUMED geocode and capacity" if kind in {"Plant","Port"} else "ASSUMED modeled location"))
node("KHI","Karachi plant","Plant",25.018,67.305,6650,"Primary plant")
node("PZU","Pezu plant","Plant",32.300,70.780,2700,"Contingency supply")
node("PORT","Karachi Port","Port",24.804,66.975,0,"Context only; export terminal outside model")
dc_rows=[
 ("KWT","Karachi West DC",24.925,66.983,2950,465000,135,290,0,1),
 ("HYD","Hyderabad DC",25.396,68.365,3400,510000,145,340,0,1),
 ("KOR","Korangi DC",24.835,67.159,3100,365000,105,310,4800000,0),
 ("JAM","Jamshoro DC",25.428,68.266,3850,385000,100,385,4100000,0),
 ("THT","Thatta DC",24.746,67.924,2450,360000,105,245,3200000,0),
 ("BDN","Badin DC",24.656,68.837,2300,325000,110,230,3000000,0),
]
for code,name,lat,lon,cap,*rest in dc_rows:
    node(code,name,"DC",lat,lon,cap,"Existing-style assumed" if rest[-1] else "Candidate assumed")
zone_inputs=[
 ("KE","Karachi East",24.909,67.107),("KW","Karachi West",24.947,66.976),("KS","Karachi South",24.845,67.024),
 ("KC","Karachi Central",24.963,67.065),("KO","Korangi",24.826,67.121),("MA","Malir",24.895,67.209),
 ("HY","Hyderabad",25.394,68.372),("JA","Jamshoro",25.429,68.267),("TH","Thatta",24.747,67.925),
 ("BA","Badin",24.656,68.839),("TA","Tando Allahyar",25.461,68.714),("MT","Matiari",25.596,68.447)]
for z,region,lat,lon in zone_inputs: node(z,region,"Demand zone",lat,lon,0,"Illustrative area centroid")
zone_by_name={r:z for z,r,*_ in zone_inputs}
plants=["KHI","PZU"]; zones=list(zone_by_name.values())
dc=write("dc_costs",pd.DataFrame(dc_rows,columns=["dc","name","lat","lon","throughput_t","fixed_monthly_pkr","handling_pkr_t","storage_t","capex_pkr","baseline_open"]).assign(holding_annual=.21,capex_months=60),"ASSUMED").set_index("dc")
dcs=list(dc.index)
locations=write("nodes",nodes).set_index("node")
supply=write("supply",[
 dict(plant="KHI",dispatch_cap_t=6650,clinker_allocation_t=6200,production_pkr_t=18600,plant_min_t=0,direct_contract_min_t=600),
 dict(plant="PZU",dispatch_cap_t=2700,clinker_allocation_t=2600,production_pkr_t=18400,plant_min_t=0,direct_contract_min_t=0)
],"ASSUMED").set_index("plant")
inv=rows(ROOT/"inputs/milestone2_dealer_policy.csv")
link=inv.groupby("region",as_index=False).agg(service_target=("service_target","first"),lead_days=("actual_lead_mean","mean"),safety_stock_bags=("safety_stock","sum"),rop_bags=("rop","sum"),hold_rate=("hold_rate","first"),storage_rate=("storage_rate","first"),unit_pkr_bag=("unit_pkr_bag","first"))
link["zone"]=link.region.map(zone_by_name)
link["safety_stock_t"]=link.safety_stock_bags/bags_per_t
link["rop_t"]=link.rop_bags/bags_per_t
link["annual_holding_rate"]=link.hold_rate+link.storage_rate
link["inventory_value_pkr_t"]=link.unit_pkr_bag*bags_per_t
inventory=write("inventory_params",link.assign(sku="OPC50",bom_version="1.0")).set_index("zone")

demand=rows(ROOT/"inputs/milestone2_monthly_demand.csv")
demand["zone"]=demand.region.map(zone_by_name)
demand["year"]=demand.month.str[:4]
# Season indices are normalized across the observed months of each zone and calendar year.
demand["seasonal_index"]=demand.gross_bags/demand.groupby(["zone","year"]).gross_bags.transform("mean")
demand["event_flag"]=np.where(demand.month.str[-2:].isin(["07","08","09"]),"Monsoon","Normal")
demand["gross_t"]=demand.gross_bags/bags_per_t
demand["fulfilled_t"]=demand.fulfilled_bags/bags_per_t
demand["sku"]="OPC50"; demand["bom_version"]="1.0"
demand=write("demand_monthly",demand)
plan=demand[(demand.month>="2025-10")&(demand.month<="2026-09")].groupby("zone").gross_t.mean().to_dict()

def distance(a,b):
    lat1,lon1,lat2,lon2=map(math.radians,[locations.at[a,"lat"],locations.at[a,"lon"],locations.at[b,"lat"],locations.at[b,"lon"]])
    h=math.sin((lat2-lat1)/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return round(max(8,6371*2*math.asin(math.sqrt(h))*(1.35 if a=="PZU" else 1.27)),1)

limit={z: (30 if z in zones[:6] else 48) for z in zones}
lane_rows=[]; rates=[]
for o,d in itertools.chain(itertools.product(plants,zones),itertools.product(plants,dcs),itertools.product(dcs,zones)):
    kind="Direct" if o in plants and d in zones else ("Linehaul" if o in plants else "Final mile")
    km=distance(o,d)
    payload={"Direct":28,"Linehaul":34,"Final mile":12}[kind]
    drive=km/(44 if kind=="Final mile" else 52)
    hours=3+drive+(6 if kind=="Linehaul" else 1)
    cost=(570+10.6*km if kind=="Direct" else (170+6.1*km if kind=="Linehaul" else 250+9.8*km))
    code=f"{o}-{d}"
    lane_rows.append(dict(lane=code,origin=o,destination=d,mode=kind,road_km=km,hours=round(hours,2),
                          feasible=int(not (kind=="Final mile" and km>260)),service_limit_h=limit.get(d,np.nan),distance_basis="Estimated great-circle × circuity"))
    rates.append(dict(lane=code,currency="PKR",pkr_t=round(cost,2),pkr_t_km=round(cost/km,4),fuel_share=.36,fuel_index=1,
                      truck_payload_t=payload,min_charge_pkr=round(cost*payload*.41),commitment_discount=.09 if kind=="Linehaul" else 0))
lanes=write("lanes_and_distances",lane_rows,"ASSUMED").set_index("lane")
rate=write("freight_rates",rates,"ASSUMED").set_index("lane")
fleet={"Direct":190,"Linehaul":170,"Final mile":420}
penalty=38000
write("constraints",[
 *[dict(rule=f"{m} fleet",limit=v,unit="equivalent trips/month",basis="Tonnes / payload, pooled planning fleet") for m,v in fleet.items()],
 *[dict(rule=f"{z} service",limit=v,unit="hours",basis="Maximum routed elapsed time including DC transfer") for z,v in limit.items()],
 dict(rule="Direct Karachi reservation",limit=600,unit="tonnes/month",basis="Contracted minimum if available, waived for outage"),
 dict(rule="DC transfer allowance",limit=4,unit="hours",basis="Cross-dock / release"),
 dict(rule="DC throughput to cycle stock",limit=5/30,unit="monthly fraction",basis="Five-day cycle stock proxy"),
 dict(rule="Unfulfilled demand penalty",limit=penalty,unit="PKR/tonne",basis="Modeled business risk penalty"),
],"ASSUMED")
paths=[]
for plant,zone in itertools.product(plants,zones):
    for hub in [None,*dcs]:
        legs=[f"{plant}-{zone}"] if hub is None else [f"{plant}-{hub}",f"{hub}-{zone}"]
        lt=lanes.loc[legs].hours.sum()+4*(hub is not None)
        if lt>limit[zone] or not lanes.loc[legs].feasible.all():
            continue
        modes=lanes.loc[legs]["mode"]
        trips={m:sum(1/rate.at[i,"truck_payload_t"] for i in legs if modes[i]==m) for m in fleet}
        annual=inventory.at[zone,"annual_holding_rate"]
        value=inventory.at[zone,"inventory_value_pkr_t"]
        # Allocate inherited zone buffers to DCs according to routed share of representative demand.
        ss_ratio=inventory.at[zone,"safety_stock_t"]/plan[zone]
        avg_stock_factor=ss_ratio+5/30 if hub else 0
        freight=rate.loc[legs].pkr_t.sum()
        paths.append(dict(path_id=f"{plant}|{hub or 'DIRECT'}|{zone}",plant=plant,dc=hub or "",zone=zone,
            legs=";".join(legs),hours=lt,km=lanes.loc[legs].road_km.sum(),production=supply.at[plant,"production_pkr_t"],freight=freight,
            handling=dc.at[hub,"handling_pkr_t"] if hub else 0,holding=avg_stock_factor*annual*value/12,stock_factor=avg_stock_factor,
            dealer_buffer_monthly_pkr=inventory.at[zone,"safety_stock_t"]*annual*value/12,**trips))
paths=write("paths",paths)
P=len(paths); D=len(dcs); Z=len(zones)
dc_idx={d:P+i for i,d in enumerate(dcs)}
zone_idx={z:P+D+i for i,z in enumerate(zones)}
N=P+D+Z
base_open={h:int(dc.at[h,"baseline_open"]) for h in dcs}
cases=[
 dict(scenario="Base"),dict(scenario="Fuel +15%",fuel=.15),dict(scenario="Demand +20%",demand_mult=1.20),
 dict(scenario="Karachi outage",outage=.75),dict(scenario="Hyderabad DC unavailable",closed="HYD"),
 dict(scenario="Volume freight discount",discount=True),
 dict(scenario="DC fixed cost +30%",fixed_mult=1.30),dict(scenario="Fleet availability −20%",fleet_mult=.80),
 dict(scenario="Service window −20%",service_mult=.80),dict(scenario="Shortage penalty −50%",penalty_mult=.50),
 dict(scenario="Karachi road rates −20%",road_mult=.80),
]
write("scenarios",pd.DataFrame(cases).fillna(""),"ASSUMED")

def settings(s):
    demand_map={z:v*s.get("demand_mult",1) for z,v in plan.items()}
    cap={p:min(supply.at[p,"dispatch_cap_t"],supply.at[p,"clinker_allocation_t"]/clinker_t_per_t)*(1-s.get("outage",0) if p=="KHI" else 1) for p in plants}
    fm={m:v*s.get("fleet_mult",1) for m,v in fleet.items()}
    mandate=0 if s.get("outage") else 600
    return demand_map,cap,fm,mandate

def solve(s,mode):
    demand_map,cap,fm,mandate=settings(s)
    objective=np.zeros(N); low=np.zeros(N); high=np.full(N,np.inf); integrality=np.zeros(N)
    A=[]; L=[]; U=[]
    def add(coefs,lb=-np.inf,ub=np.inf):
        v=np.zeros(N)
        for j,x in coefs.items(): v[j]=x
        A.append(v); L.append(lb); U.append(ub)
    for z in zones:
        add({**{i:1 for i,x in paths.iterrows() if x.zone==z},zone_idx[z]:1},demand_map[z],demand_map[z])
        objective[zone_idx[z]]=penalty*s.get("penalty_mult",1)
    for p in plants:
        add({i:1 for i,x in paths.iterrows() if x.plant==p},supply.at[p,"plant_min_t"],cap[p])
    add({i:1 for i,x in paths.iterrows() if x.plant=="KHI" and not x.dc},mandate)
    for m in fleet:
        add({i:x[m] for i,x in paths.iterrows()},ub=fm[m])
    for h,j in dc_idx.items():
        fixed=dc.at[h,"fixed_monthly_pkr"]*s.get("fixed_mult",1)
        capital=dc.at[h,"capex_pkr"]/dc.at[h,"capex_months"]
        objective[j]=fixed+capital
        high[j]=0 if s.get("closed")==h else 1
        integrality[j]=int(mode=="MILP")
        if mode in {"Baseline","LP"}:
            low[j]=high[j]=min(base_open[h],high[j])
        add({**{i:1 for i,x in paths.iterrows() if x.dc==h},j:-dc.at[h,"throughput_t"]},ub=0)
        add({**{i:x.stock_factor for i,x in paths.iterrows() if x.dc==h},j:-dc.at[h,"storage_t"]},ub=0)
    freight={}
    for i,x in paths.iterrows():
        f=sum(rate.at[k,"pkr_t"]*(1+s.get("fuel",0)*rate.at[k,"fuel_share"])
              *(1-rate.at[k,"commitment_discount"] if s.get("discount") else 1)
              *(s.get("road_mult",1) if k.startswith("KHI-") else 1)
              for k in x.legs.split(";"))
        freight[i]=f
        objective[i]=x.production+f+x.handling+x.holding
        if x.hours>limit[x.zone]*s.get("service_mult",1): high[i]=0
    if s.get("discount"):
        # Published scenario assumes an external regional commitment underwrites the tariff.
        # Track case eligibility by reported aggregate linehaul; no unmodeled shortfall fee.
        add({i:1 for i,x in paths.iterrows() if x.dc},lb=1000)
    if mode=="Baseline":
        # Existing-style priority rule: large call-offs first, minimum direct reservation first,
        # then preferred existing DC, direct overflow, alternative existing hub.
        q=np.zeros(N)
        for h,j in dc_idx.items(): q[j]=low[j]
        remain=demand_map.copy()
        used_p=defaultdict(float); used_dc=defaultdict(float); stock=defaultdict(float); trips=defaultdict(float)
        def allocate(i,qty):
            x=paths.loc[i]
            if high[i]==0 or (x.dc and q[dc_idx[x.dc]]==0):return 0
            room=[qty,remain[x.zone],cap[x.plant]-used_p[x.plant]]
            if x.dc:room.extend([dc.at[x.dc,"throughput_t"]-used_dc[x.dc],(dc.at[x.dc,"storage_t"]-stock[x.dc])/x.stock_factor])
            room.extend((fm[m]-trips[m])/x[m] for m in fleet if x[m]>0)
            v=max(0,min(room))
            q[i]+=v; remain[x.zone]-=v; used_p[x.plant]+=v
            if x.dc: used_dc[x.dc]+=v; stock[x.dc]+=v*x.stock_factor
            for m in fleet:trips[m]+=v*x[m]
            return v
        residual=mandate
        for i,x in paths[(paths.plant=="KHI") & (paths.dc=="")].sort_values("hours").iterrows():
            residual-=allocate(i,residual)
        for z in sorted(zones,key=lambda k:-demand_map[k]):
            preferred="KWT" if z in zones[:6] else "HYD"
            indices=paths[paths.zone==z].index
            ranked=sorted(indices,key=lambda i:(paths.at[i,"plant"]!="KHI",0 if paths.at[i,"dc"]==preferred else (1 if paths.at[i,"dc"]=="" else 2),paths.at[i,"hours"]))
            for i in ranked:allocate(i,remain[z])
            q[zone_idx[z]]=max(0,remain[z])
        status="Rule-based feasible" if np.all(np.array(A)@q>=np.array(L)-1e-6) and np.all(np.array(A)@q<=np.array(U)+1e-6) else "Infeasible baseline rule"
    elif pulp:
        problem=pulp.LpProblem("Lucky_Cement",pulp.LpMinimize)
        variables=[pulp.LpVariable(f"x{j}",low[j],None if np.isinf(high[j]) else high[j],
                     "Binary" if integrality[j] and high[j]==1 else "Continuous") for j in range(N)]
        problem+=pulp.lpSum(c*v for c,v in zip(objective,variables) if c)
        for vector,l,u in zip(A,L,U):
            expression=pulp.lpSum(vector[j]*variables[j] for j in np.flatnonzero(vector))
            if l==u:problem+=expression==l
            else:
                if np.isfinite(l):problem+=expression>=l
                if np.isfinite(u):problem+=expression<=u
        problem.solve(pulp.PULP_CBC_CMD(msg=False,threads=1,gapRel=1e-8))
        status=pulp.LpStatus[problem.status]
        q=np.array([v.value() or 0 for v in variables]) if status=="Optimal" else None
        status += " (PuLP/CBC)"
    else:
        fit=milp(objective,integrality=integrality,bounds=Bounds(low,high),constraints=LinearConstraint(A,L,U),
                 options={"mip_rel_gap":1e-8})
        q=fit.x if fit.success else None
        status="Optimal (SciPy/HiGHS)" if fit.success else fit.message
    if q is None:
        return None,status,objective,freight
    assert np.all(q>=low-1e-5) and np.all(q<=high+1e-5)
    if not status.startswith("Infeasible"):
        assert np.all(np.array(A)@q>=np.array(L)-1e-4) and np.all(np.array(A)@q<=np.array(U)+1e-4)
    return q,status,objective,freight

summary=[]; flow=[]; use=[]; coverage=[]
for s,mode in itertools.product(cases,["Baseline","LP","MILP"]):
    q,status,obj,fr=solve(s,mode); scenario=s["scenario"]
    demand_map,cap,fm,_=settings(s)
    if q is None:
        summary.append(dict(scenario=scenario,plan=mode,status=status));continue
    correct=dict.fromkeys(["production_pkr","freight_pkr","handling_pkr","dc_holding_pkr"],0.)
    for i,x in paths.iterrows():
        qty=q[i]
        if qty<=1e-7:continue
        record=dict(scenario=scenario,plan=mode,path_id=x.path_id,plant=x.plant,dc=x.dc,zone=x.zone,tonnes=qty,
            hours=x.hours,km=x.km,production_pkr=qty*x.production,freight_pkr=qty*fr[i],
            handling_pkr=qty*x.handling,dc_holding_pkr=qty*x.holding)
        flow.append(record)
        for k in correct: correct[k]+=record[k]
    fixed=sum(q[j]*dc.at[d,"fixed_monthly_pkr"]*s.get("fixed_mult",1) for d,j in dc_idx.items())
    capex=sum(q[j]*dc.at[d,"capex_pkr"] for d,j in dc_idx.items())
    capex_month=sum(q[j]*dc.at[d,"capex_pkr"]/dc.at[d,"capex_months"] for d,j in dc_idx.items())
    missing=sum(q[j] for j in zone_idx.values()); total=sum(demand_map.values())
    buffer_cost=paths.groupby("zone").dealer_buffer_monthly_pkr.first().sum()
    shortage=missing*penalty*s.get("penalty_mult",1)
    landed=sum(correct.values())+fixed+capex_month+buffer_cost
    assert math.isclose(landed+shortage,obj@q+buffer_cost,rel_tol=1e-8)
    heads=" / ".join(d for d,j in dc_idx.items() if q[j]>.5) or "Direct only"
    summary.append(dict(scenario=scenario,plan=mode,status=status,demand_t=total,served_t=total-missing,unserved_t=missing,
        coverage=(total-missing)/total,**correct,fixed_pkr=fixed,capex_pkr=capex,monthly_capex_pkr=capex_month,
        dealer_holding_pkr=buffer_cost,landed_pkr=landed,shortage_pkr=shortage,total_pkr=landed+shortage,
        landed_pkr_t=landed/(total-missing) if total>missing else None,footprint=heads))
    for z in zones:
        coverage.append(dict(scenario=scenario,plan=mode,zone=z,demand_t=demand_map[z],unserved_t=q[zone_idx[z]],
                             served_t=demand_map[z]-q[zone_idx[z]],coverage=1-q[zone_idx[z]]/demand_map[z]))
    for p in plants:
        served=sum(q[i] for i,x in paths.iterrows() if x.plant==p)
        use.append(dict(scenario=scenario,plan=mode,node=p,kind="Plant dispatch",used=served,capacity=cap[p],unit="t",utilization=served/cap[p]))
    for h,j in dc_idx.items():
        for kind,col,key in [("DC throughput","throughput_t",None),("DC storage","storage_t","stock_factor")]:
            served=sum(q[i]*(x[key] if key else 1) for i,x in paths.iterrows() if x.dc==h)
            available=dc.at[h,col]*q[j]
            use.append(dict(scenario=scenario,plan=mode,node=h,kind=kind,used=served,capacity=available,unit="t",utilization=served/available if available else None))
    for m in fleet:
        served=sum(q[i]*x[m] for i,x in paths.iterrows())
        use.append(dict(scenario=scenario,plan=mode,node=m,kind="Fleet",used=served,capacity=fm[m],unit="trip equivalents",utilization=served/fm[m]))
summary=write("plan_summary",summary); flow=write("plan_flows",flow); util=write("utilisation",use); coverage=write("zone_coverage",coverage)

historical=[]; legs=[]
for row in demand.itertuples():
    start=pd.Timestamp(row.month+"-01")
    rem=int(row.fulfilled_bags)
    zone=row.zone
    hub="KWT" if zone in zones[:6] else "HYD"
    choices=[f"KHI|DIRECT|{zone}",f"KHI|{hub}|{zone}"]
    p=paths.set_index("path_id")
    while rem:
        path=choices[int(rng.random()<.72)]
        x=p.loc[path]
        leg_ids=x.legs.split(";")
        norm_payload=min(rate.at[k,"truck_payload_t"] for k in leg_ids)
        qty=min(rem,int(rng.integers(80,176)),norm_payload*bags_per_t)
        rem-=qty
        date=start+pd.Timedelta(days=int(rng.integers(start.days_in_month)),hours=int(rng.integers(5,18)))
        expected=date+pd.Timedelta(hours=limit[zone])
        rain=row.event_flag=="Monsoon"
        extra=max(0,float(rng.normal(6.5 if rain else 2,6)))+(18 if rng.random()<(.11 if rain else .055) else 0)
        delivered=date+pd.Timedelta(hours=x.hours+extra)
        damage=int(rng.binomial(qty,.004 if rain else .002))
        open_order=delivered>=pd.Timestamp("2026-10-01")
        oid=f"ORD-{len(historical)+1:06d}"
        ton=qty/bags_per_t
        invoiced=0; tkm=0
        for position,lane in enumerate(leg_ids,1):
            factor=1+(.05 if rain else 0)+.025*math.sin((start.month-1)*math.pi/6)
            charge=max(rate.at[lane,"min_charge_pkr"],ton*rate.at[lane,"pkr_t"]*factor)
            # Each synthetic order is a consignment. Equivalent trips allocate shared capacity.
            tkm+=ton*lanes.at[lane,"road_km"];invoiced+=charge
            legs.append(dict(shipment_id=oid,leg_number=position,lane=lane,tonnes=ton,tonne_km=ton*lanes.at[lane,"road_km"],
                             allocated_trip_equivalents=ton/rate.at[lane,"truck_payload_t"],freight_pkr=round(charge,2)))
        breach=delivered>expected
        historical.append(dict(shipment_id=oid,order_id=oid,month=row.month,zone=zone,sku="OPC50",bom_version="1.0",path_id=path,
            lane=leg_ids[-1],origin=x.plant,dc=x.dc,dispatch=date.isoformat(timespec="seconds"),promised=expected.isoformat(timespec="seconds"),
            delivered="" if open_order else delivered.isoformat(timespec="seconds"),bags=qty,tonnes=ton,tonne_km=tkm,
            freight_pkr=round(invoiced,2),damage_bags=damage if not open_order else None,
            otif=int(not breach and damage==0) if not open_order else None,status="Open" if open_order else "Delivered",
            exception="Open at cut-off" if open_order else ("Late + damage" if breach and damage else ("Late" if breach else ("Damage" if damage else "None")))))
ship=write("shipments",historical,"SYNTHETIC")
leg=write("shipment_legs",legs,"SYNTHETIC")
sm=ship.assign(eligible=ship.status.eq("Delivered").astype(int),on_time=((ship.status=="Delivered")&(ship.delivered<=ship.promised)).astype(int))
dash=write("dashboard_shipments",sm.groupby(["month","zone","lane"],as_index=False).agg(
    shipments=("shipment_id","count"),tonnes=("tonnes","sum"),tonne_km=("tonne_km","sum"),freight=("freight_pkr","sum"),
    completed=("eligible","sum"),on_time=("on_time","sum"),otif=("otif","sum"),damage=("damage_bags","sum")))
write("dashboard_exceptions",ship.groupby(["month","zone","exception"],as_index=False).size())
counts=ship.groupby(["month","zone"]).bags.sum()
ordered=demand.set_index(["month","zone"]).fulfilled_bags
leg_sum=leg.groupby("shipment_id").freight_pkr.sum()
cost_components=["production_pkr","freight_pkr","handling_pkr","dc_holding_pkr","fixed_pkr","monthly_capex_pkr","dealer_holding_pkr","shortage_pkr"]
valid={
 "At least 15,000 unique consignment orders":len(ship)>=15000 and ship.shipment_id.is_unique,
 "Thirty-six zone demand observations for each zone":demand.groupby("zone").month.nunique().eq(36).all(),
 "Rows inherit identical monthly fulfilled bags":counts.reindex(ordered.index,fill_value=0).eq(ordered).all(),
 "Shipment unit conversion":np.allclose(ship.tonnes*bags_per_t,ship.bags),
 "Truck payload limits":leg.tonnes.le(leg.lane.map(rate.truck_payload_t)).all(),
 "Lanes and shipment identifiers resolve":leg.lane.isin(lanes.index).all() and leg.shipment_id.isin(ship.shipment_id).all(),
 "Final delivery after dispatch":ship[ship.status.eq("Delivered")].eval("delivered > dispatch").all(),
 "Open events leave service and damage blank":ship[ship.status.eq("Open")][["otif","damage_bags"]].isna().all().all(),
 "Shipment freight ties to leg cost":np.allclose(leg_sum.reindex(ship.shipment_id),ship.freight_pkr,atol=.011),
 "Seasonal indices mean 1.0 per observed zone-year":np.allclose(demand.groupby(["zone","year"]).seasonal_index.mean(),1),
 "Every plan reconciles served and unserved quantities":np.allclose(summary.served_t+summary.unserved_t,summary.demand_t),
 "Relevant cost equals sum of components":np.allclose(summary[cost_components].sum(axis=1),summary.total_pkr),
 "Facility and fleet limits hold":(util.used<=util.capacity+1e-4).all(),
 "Base MILP no more expensive than equivalent fixed footprint":summary.query('scenario=="Base" and plan=="MILP"').total_pkr.iloc[0]<=summary.query('scenario=="Base" and plan=="LP"').total_pkr.iloc[0]+.01,
 "Upstream approved BOM read and respected":clinker_t_per_t>0 and bags_per_t==20,
}
assert all(valid.values()),valid
pd.DataFrame(valid.items(),columns=["check","passed"]).to_csv(ROOT/"04_Reports/validation.csv",index=False)
print(f"{len(ship):,} shipments; {len(leg):,} legs; {len(demand):,} zone-months; {len(valid)} checks passed")
print(summary[["scenario","plan","status","coverage","total_pkr","footprint"]].to_string(index=False))
