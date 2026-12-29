"""Reproduce the synthetic records and policy evaluation with seed 42."""
from pathlib import Path
from collections import defaultdict, deque
from statistics import NormalDist
import math
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "01_Data"
DATA.mkdir(exist_ok=True)
rng = np.random.default_rng(42)
dates = pd.date_range("2023-10-01", "2026-09-30", freq="D")
n, split = len(dates), 731
bom = pd.read_csv(ROOT / "00_BOM/bom_lines.csv", dtype={"version": str})
header = pd.read_csv(ROOT / "00_BOM/bom_header.csv", dtype={"version": str})
assert header.approval_status.str.startswith("Approved").all()
usage = bom.set_index("component_id").gross_usage.to_dict()
clinker = usage["CLINKER"]
use = {k: usage[k] * clinker for k in ["LIME", "CLAY", "IRON"]}
use.update(GYPSUM=usage["GYPSUM"], BAG=usage["BAG"], FUEL=clinker * .11)
material = pd.read_csv(ROOT / "00_BOM/material_master.csv").set_index("item_id")
assert set(use).issubset(material.index)

def save(name, rows):
    frame = rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows)
    frame.assign(provenance="SYNTHETIC" if name in {"demand_daily","inventory_daily","replenishment_orders","replenishment_receipts","suppliers_and_lead_times","exceptions","production_plan"} else "DERIVED").to_csv(DATA / (name+".csv"),index=False)
    return frame

def ceil_to(x, step):
    return math.ceil(x/step)*step

def floor_to(x, step):
    return math.floor(x/step)*step

zones = ["Karachi East","Karachi West","Karachi South","Karachi Central","Korangi","Malir",
         "Hyderabad","Jamshoro","Thatta","Badin","Tando Allahyar","Matiari"]
sites, configs, demands, drivers = [], {}, {}, {}
month = dates.month.to_numpy()
monsoon = np.isin(month,[7,8,9])
weekly = np.where(dates.dayofweek.to_numpy()==6,.56,1.07)
terrain = np.where(monsoon,.83,1.04)*weekly*(1+.08*np.sin(np.arange(n)*2*np.pi/365))
promo = rng.random(n)<.05

def register(item, site, region, mean, cap, step, moq, horizon, order_cost, shortage):
    m = material.loc[item]
    k = item+"|"+site
    sites.append(dict(series=k,item=item,site=site,region=region,bin="Dry bag store" if item=="OPC50" else ("MRO cage" if item in ["FILTER","NOZZLE"] else m.material_class),
                      capacity=cap,uom=m.uom))
    configs[k] = dict(series=k,item=item,site=site,region=region,uom=m.uom,unit=float(m.cost_base_pkr),
                      mean=mean,capacity=cap,multiple=step,moq=moq,lead=horizon,order_cost=order_cost,
                      shortage=shortage,hold_rate=.18,storage_rate=.03,
                      current_rop=min(cap-moq,ceil_to(mean*(horizon+1),step)),
                      lot=min(cap,floor_to(max(moq,mean*6),step)),
                      current_review="Every 3 calendar days",supplier="SRC-"+item+("-"+str(horizon) if item=="OPC50" else ""))
    drivers[k]=(rng.normal(0,1,(n,2)),rng.random((n,3)))

for i, region in enumerate(zones):
    for j in range(2):
        loc=f"D{i*2+j+1:02d}"
        mean=(265 if i<6 else 150)*(1.12 if j==0 else .87)
        lead=2 if i<6 else 4
        register("OPC50",loc,region,mean,5000 if i<6 else 3800,20,600,lead,3200+600*(i>=6),420)
        demands["OPC50|"+loc]=np.maximum(0,np.rint(mean*terrain*(1+.26*promo)*rng.lognormal(-.04,.28,n))).astype(int)

def simulate(key,demand,rop,lot,review=1,lead_factor=1,disrupt=False,hold_factor=1,detail=False):
    c=configs[key]
    z,u=drivers[key]
    orders=[]
    shipments=[]
    plan=defaultdict(list)
    stock=min(c["capacity"],max(rop,lot))
    batches=deque([(0,stock)])
    onorder=0
    ledger=[]
    for t,d in enumerate(demand):
        opening=stock
        arrivals=plan.pop(t,[])
        received=sum(q for _,q in arrivals)
        onorder-=received
        for _,q in arrivals:
            batches.append((t,q))
        stock+=received
        # Damaged returns are reported separately and excluded from sellable inventory.
        returns=int(d*.025) if c["item"]=="OPC50" and u[t,1]<.045 else 0
        writeoff=min(stock,max(1,int(stock*.008))) if u[t,1]<.01 and stock else 0
        reason=("moisture damage" if c["item"]=="OPC50" else "handling loss")
        aged_cut=60 if c["item"]=="OPC50" else 90
        if t%30==0 and batches and t-batches[0][0]>2*aged_cut and stock:
            writeoff=min(stock,max(writeoff,batches[0][1]//4))
            reason="aged stock write-off"
        if t%30==0 and .01<=u[t,1]<.023 and stock and writeoff==0:
            writeoff=1
            reason="cycle-count variance"
        served=min(d,stock-writeoff)
        issue=served+writeoff
        while issue:
            since,qty=batches.popleft()
            take=min(qty,issue)
            issue-=take
            if qty>take:
                batches.appendleft((since,qty-take))
        stock-=served+writeoff
        place=0
        if t%review==0 and stock+onorder<=rop:
            room=floor_to(c["capacity"]-stock-onorder,c["multiple"])
            place=min(room,max(lot,ceil_to(rop+1-stock-onorder,c["multiple"])))
            if place>=c["moq"]:
                delay=4 if disrupt and split+80<=t<split+120 else 0
                lt=max(1,round(c["lead"]*lead_factor + z[t,0]*(.95+c["lead"]*.14) + 2*(monsoon[t] and u[t,0]<.30)+delay))
                partial=bool(u[t,2]<.12 and place>=2)
                early=int(.65*place) if partial else place
                late=place-early
                order_id=f"{key}-{t:04d}"
                expected=t+max(1,round(c["lead"]*lead_factor))
                receipts=[(t+lt,early)]+([(t+lt+2,late)] if late else [])
                for idx,(day,q) in enumerate(receipts,1):
                    plan[day].append((order_id,q))
                    shipments.append((order_id,idx,day,q))
                orders.append((order_id,t,place,expected,receipts[-1][0],partial))
                onorder+=place
            else:
                place=0
        aged=sum(q for since,q in batches if t-since>=aged_cut)
        lost=d-served
        costs=(stock*c["unit"]*(c["hold_rate"]+c["storage_rate"])*hold_factor/365
              + bool(place)*c["order_cost"] + lost*c["shortage"]+writeoff*c["unit"])
        ledger.append((int(d),int(served),int(lost),int(opening),received,-writeoff,stock,onorder,place,returns,
                       aged,reason if writeoff else "",costs))
    return ledger,orders,shipments

baseline={}
for k,d in demands.items():
    c=configs[k]
    baseline[k]=simulate(k,d,c["current_rop"],c["lot"],review=3)
# Orders from dealer nodes become planned good-stock production, lagged one day.
# Opening dealer stock is modeled as opening balances, so it does not enter this period's production queue.
orders_total=np.sum([[row[8] for row in v[0]] for v in baseline.values()],axis=0)
production=np.r_[0,orders_total[:-1]]
for item,mult in use.items():
    m=material.loc[item]
    demand=np.ceil(production*mult).astype(int)
    mean=float(demand.mean())
    step=500 if m.uom=="kg" else 100
    cap=ceil_to(max(mean*(float(m.lead_base_days)*3+18),m.moq*4),step)
    register(item,"KHI-PLANT","Karachi plant",mean,cap,step,int(m.moq),int(m.lead_base_days),12000,max(3,float(m.cost_base_pkr)*.38))
    demands[item+"|KHI-PLANT"]=demand
for item,prob in [("FILTER",.07),("NOZZLE",.035)]:
    m=material.loc[item]
    demand=np.where(rng.random(n)<prob,rng.integers(1,5,n),0)
    register(item,"KHI-PLANT","Karachi plant",float(demand.mean()),65,1,int(m.moq),int(m.lead_base_days),4600,float(m.cost_base_pkr)*2)
    demands[item+"|KHI-PLANT"]=demand
for k,c in configs.items():
    if k not in baseline:
        baseline[k]=simulate(k,demands[k],c["current_rop"],c["lot"],review=3)

def when(day):
    return (dates[0]+pd.Timedelta(days=day)).strftime("%Y-%m-%d")

def parameters(k,service=.95,lead_factor=1,vol_factor=1,hold_factor=1):
    c=configs[k]
    d=demands[k][:split]
    obs=np.array([last-t for _,t,_,_,last,_ in baseline[k][1] if last<split],dtype=float)
    l=float(obs.mean()) if len(obs) else float(c["lead"])
    sl=float(obs.std(ddof=1)) if len(obs)>1 else 0
    mu=float(d.mean())
    sd=float(d.std(ddof=1))*vol_factor
    l*=lead_factor
    sl*=lead_factor
    z=NormalDist().inv_cdf(service)
    dlt=mu*l
    dlt_sd=math.sqrt(l*sd**2+mu**2*sl**2)
    ss=z*dlt_sd
    h=c["unit"]*(c["hold_rate"]+c["storage_rate"])*hold_factor
    eoq=math.sqrt(2*365*mu*c["order_cost"]/h)
    lot=min(c["capacity"],max(ceil_to(c["moq"],c["multiple"]),ceil_to(eoq,c["multiple"])))
    # For intermittent spares, use empirical sums over historical actual lead lengths.
    # With sparse receipts, use the nominal length. Only training demand enters quantiles.
    empirical=[float(np.quantile(np.convolve(d,np.ones(max(1,round(l))),mode="valid"),service))] if c["item"] in {"FILTER","NOZZLE"} else []
    raw_rop=empirical[0] if empirical else dlt+ss
    rop=min(c["capacity"]-c["moq"],max(0,math.ceil(raw_rop)))
    return dict(series=k,mean_daily=mu,sd_daily=sd,actual_lead_mean=l,actual_lead_sd=sl,training_receipts=len(obs),
                service_target=service,z=z,dlt=dlt,dlt_sd=dlt_sd,safety_stock=ss,raw_rop=raw_rop,
                rop=rop,annual_demand=mu*365,annual_holding_per_unit=h,eoq=eoq,lot=lot,
                method="Empirical rolling nominal-median window approximation" if empirical else "Independent variable demand and lead time")

date_rows,inv_rows, order_rows, ship_rows, exceptions, supplier_rows, metrics,panel=[],[],[],[],[],[],[],[]
for k,c in configs.items():
    led,orders,receipts=baseline[k]
    series_daily=[]
    for t,row in enumerate(led):
        d,f,loss,op,recv,adj,close,oo,place,ret,aged,reason,cost=row
        day=when(t)
        date_rows.append(dict(date=day,series=k,item=c["item"],site=c["site"],gross_demand=d,fulfilled=f,lost=loss,returns_rejected=ret,
                              promotion=int(promo[t] and c["item"]=="OPC50"),season="Monsoon" if monsoon[t] else "Other",
                              stockout=int(loss>0),bom_version="1.0" if c["item"] not in {"FILTER","NOZZLE"} else "Equipment link"))
        inv_rows.append(dict(date=day,series=k,opening=op,receipts=recv,issues=f,adjustments=adj,closing=close,on_order=oo,
                             inventory_position=close+oo,allocated=0,backorders=0,ordered=place,aged_units=aged,
                             stock_value_pkr=close*c["unit"],relevant_cost_pkr=cost))
        if loss:
            causes="Demand surge" if d>c["mean"]*1.3 else ("Replenishment pending" if oo else "Trigger/lot constraint")
            exceptions.append(dict(date=day,series=k,event="stockout",proxy_cause=causes,units=loss))
            if loss and oo==0:
                exceptions.append(dict(date=day,series=k,event="emergency replenishment candidate",proxy_cause="Uncovered lost demand",units=loss))
        if adj:
            exceptions.append(dict(date=day,series=k,event=reason,proxy_cause="Synthetic inventory adjustment",units=-adj))
        if aged and t%30==0:
            exceptions.append(dict(date=day,series=k,event="aging watch",proxy_cause="FIFO age threshold",units=aged))
    for oid,t,q,exp,complete,partial in orders:
        order_rows.append(dict(order_id=oid,pr_id="PR-"+oid,series=k,supplier=c["supplier"],order_date=when(t),
                               approval_date=when(t),ordered_qty=q,expected_date=when(exp),
                               actual_receipt_date=when(complete) if complete<n else "",actual_lead_days=complete-t if complete<n else None,
                               partial=int(partial),status="Completed" if complete<n else "Open"))
    for oid,leg,day,q in receipts:
        if day<n:
            ship_rows.append(dict(order_id=oid,line=leg,series=k,receipt_date=when(day),quantity=q))
    obs=[o for o in orders if o[4]<n]
    lt=[o[4]-o[1] for o in obs]
    supplier_rows.append(dict(series=k,supplier=c["supplier"],item=c["item"],promised_lead_days=c["lead"],eligible=len(obs),
                              actual_mean_days=float(np.mean(lt)) if lt else None,actual_sd_days=float(np.std(lt,ddof=1)) if len(lt)>1 else None,
                              on_time=sum(o[4]<=o[3] for o in obs)/len(obs) if obs else None))
    p=parameters(k)
    metrics.append(p)
    latest=led[-1]
    val=sum(x[1] for x in led)*c["unit"]
    cv=p["sd_daily"]/p["mean_daily"] if p["mean_daily"] else math.inf
    panel.append(dict(series=k,item=c["item"],site=c["site"],region=c["region"],uom=c["uom"],
                      closing=latest[6],on_order=latest[7],position=sum(latest[6:8]),aged=latest[10],current_rop=c["current_rop"],recommended_rop=p["rop"],lot=p["lot"],
                      alert=bool(sum(latest[6:8])<=p["rop"]),above_rop_plus_lot=max(0,latest[6]-p["rop"]-p["lot"]),
                      capacity_used=latest[6]/c["capacity"],training_cv=cv,consumption_pkr=val,
                      XYZ="X" if cv<=.5 else ("Y" if cv<=1 else "Z"),days_supply=latest[6]/p["mean_daily"] if p["mean_daily"] else 0,
                      stock_value_pkr=latest[6]*c["unit"]))
catalog=pd.DataFrame(panel).sort_values("consumption_pkr",ascending=False)
prior=(catalog.consumption_pkr.cumsum()-catalog.consumption_pkr)/catalog.consumption_pkr.sum()
catalog["ABC"]=np.where(prior<.8,"A",np.where(prior<.95,"B","C"))
stock=save("inventory_daily",inv_rows)
dem=save("demand_daily",date_rows)
orders=save("replenishment_orders",order_rows)
receipts=save("replenishment_receipts",ship_rows)
save("exceptions",exceptions)
save("suppliers_and_lead_times",supplier_rows)
save("sites_and_locations",sites)
save("costs_and_policy",list(configs.values()))
save("policy_parameters",metrics)
save("position_snapshot",catalog)
save("production_plan",[dict(date=when(i),good_bags=int(q),parent_sku="OPC50",bom_version="1.0") for i,q in enumerate(production)])
save("product_and_bom",bom.assign(output_sku="OPC50"))

cases=[("Base",.95,1,1,1,False),("Lead +30%",.95,1.3,1,1,False),("Volatility +25%",.95,1,1.25,1,False),
       ("Service 90%",.90,1,1,1,False),("Service 95%",.95,1,1,1,False),("Service 98%",.98,1,1,1,False),
       ("Holding +20%",.95,1,1,1.2,False),("Supplier disruption",.95,1,1,1,True)]
results=[]
monthly=[]
risks=[]
for name,s,l,v,h,dis in cases:
    for k,c in configs.items():
        d=demands[k].copy()
        if v!=1:
            reference=d[:split].mean()
            d[split:]=np.maximum(0,np.rint(reference+(d[split:]-reference)*v))
        p=parameters(k,s,l,v,h)
        for label,rop,lot,review in [("Baseline",c["current_rop"],c["lot"],3),("Proposed",p["rop"],p["lot"],1)]:
            ledger,oo,rr=simulate(k,d,rop,lot,review=review,lead_factor=l,disrupt=dis,hold_factor=h)
            test=ledger[split:]
            exposure=sum(x[2] for x in test)*c["shortage"]
            kpi=dict(scenario=name,policy=label,series=k,item=c["item"],region=c["region"],scope="Dealer OPC" if c["item"]=="OPC50" else "Plant inputs",
                demand_units=sum(x[0] for x in test),fulfilled_units=sum(x[1] for x in test),lost_units=sum(x[2] for x in test),
                stockout_days=sum(x[2]>0 for x in test),used_days=sum(x[0]>0 for x in test),order_count=sum(x[8]>0 for x in test),
                avg_inventory_pkr=sum(x[6] for x in test)*c["unit"]/len(test),
                usage_value_pkr=sum(x[1] for x in test)*c["unit"],shortage_exposure_pkr=exposure,
                relevant_cost_pkr=sum(x[12] for x in test),rop=rop,lot=lot)
            results.append(kpi)
            if name=="Base":
                for i,x in enumerate(test,split):
                    monthly.append(dict(month=when(i)[:7],policy=label,series=k,item=c["item"],region=c["region"],
                                        demand_value=x[0]*c["unit"],fulfilled_value=x[1]*c["unit"],stockout=int(x[2]>0),
                                        value=x[6]*c["unit"],cost=x[12],day=when(i),late_shortage=int(x[2]>0 and x[7]>0)))
                    if c["item"] in use and x[2]>0:
                        risks.append(dict(date=when(i),policy=label,component=c["item"],unfilled_component_units=x[2],uom=c["uom"]))
res=save("scenario_results",results)
save("monthly_dashboard",pd.DataFrame(monthly).groupby(["month","policy","series","item","region"],as_index=False)
     .agg(demand_value=("demand_value","sum"),fulfilled_value=("fulfilled_value","sum"),stockouts=("stockout","sum"),
          avg_inventory_pkr=("value","mean"),day_count=("day","count"),cost=("cost","sum"),pending_supply_stockouts=("late_shortage","sum")))
save("production_material_risk",risks)
joined=dem.merge(stock,on=["date","series"],validate="one_to_one")
received=receipts.groupby(["receipt_date","series"]).quantity.sum()
actual=stock.set_index(["date","series"]).receipts
by_order=receipts.groupby("order_id").quantity.sum()
complete=orders.loc[orders.status.eq("Completed")].set_index("order_id")
chain=stock.sort_values(["series","date"])
prev=chain.groupby("series").closing.shift()
opening_mask=prev.notna()
prev_oo=chain.groupby("series").on_order.shift()
rolling_open=chain.on_order.eq(prev_oo.fillna(0)+chain.ordered-chain.receipts)
validation={
    "Demand minimum and unique series-date":len(dem)>=25000 and not dem.duplicated(["series","date"]).any(),
    "At least 24 months":len(dates)>=730,
    "One day per item-location over the entire period":dem.groupby("series").date.nunique().eq(n).all(),
    "Stock roll-forward":(stock.opening+stock.receipts-stock.issues+stock.adjustments==stock.closing).all(),
    "Opening stock ties to prior closing":chain.opening[opening_mask].eq(prev[opening_mask]).all(),
    "Open order roll-forward":rolling_open.all(),
    "Demand splits into fulfilled and lost":(dem.gross_demand==dem.fulfilled+dem.lost).all(),
    "Issues tie to fulfilled demand":joined.fulfilled.eq(joined.issues).all(),
    "Inventory position equation":stock.inventory_position.eq(stock.closing+stock.on_order-stock.backorders).all(),
    "No negative stock and no capacity breach":(stock.closing>=0).all() and (stock.inventory_position<=stock.series.map({k:c["capacity"] for k,c in configs.items()})).all(),
    "Receipt and inventory quantities reconcile":actual.eq(received.reindex(actual.index,fill_value=0)).all(),
    "Receipts have known order IDs":receipts.order_id.isin(orders.order_id).all(),
    "Completed order quantities reconcile":complete.ordered_qty.eq(by_order.reindex(complete.index)).all(),
    "Receipt date after ordering":all(receipts.receipt_date>receipts.order_id.map(orders.set_index("order_id").order_date)),
    "No order assessed with future completion in training":all(x["training_receipts"]==sum(last<split for _,t,q,e,last,p in baseline[x["series"]][1]) for x in metrics),
    "Operational quantities generated from approved BOM":all(np.array_equal(demands[k+"|KHI-PLANT"],np.ceil(production*u)) for k,u in use.items()),
    "95% and base scenarios reproduce identically":res[res.scenario=="Base"].drop(columns="scenario").reset_index(drop=True).equals(res[res.scenario=="Service 95%"].drop(columns="scenario").reset_index(drop=True)),
}
assert all(validation.values()),validation
pd.DataFrame(validation.items(),columns=["check","passed"]).to_csv(ROOT/"04_Reports"/"validation_checks.csv",index=False)
print(f"{len(dem):,} demand observations, {len(configs)} series and {len(validation)} passed checks")
