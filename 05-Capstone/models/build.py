from pathlib import Path
import csv,json,math,random,datetime as dt,zipfile,xml.etree.ElementTree as ET,sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import confusion_matrix,accuracy_score,precision_score,recall_score,f1_score,roc_auc_score
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'data'; D.mkdir(exist_ok=True)
def write(name,rows):
    with (D/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)
def read(name):
    with (D/name).open() as f:return list(csv.DictReader(f))
# Preserve source workbook, extract cached values with exact cell lineage; no recalc/edit.
if len(sys.argv)>1:
    z=zipfile.ZipFile(sys.argv[1]); ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    sheets={i:{c.attrib['r']:float(c.find('m:v',ns).text) for c in ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).findall('.//m:c',ns) if c.find('m:v',ns) is not None and c.find('m:v',ns).text is not None and c.get('t','n')=='n'} for i in [3,5,6]}
    mapping={'local_kt':(5,30),'export_kt':(5,36),'dispatch_kt':(5,38),'production_kt':(5,116),'capacity_kt':(5,117),'industry_kt':(5,19),'revenue_kpkr':(6,10),'cogs_signed_kpkr':(6,11),'gross_profit_kpkr':(6,12),'distribution_signed_kpkr':(6,13),'pat_kpkr':(6,23),'stores_kpkr':(5,240),'stock_kpkr':(5,241),'receivables_kpkr':(5,242),'payables_kpkr':(5,245),'working_capital_kpkr':(5,255),'fuel_power_kpkr':(5,82),'raw_kpkr':(5,80),'packing_kpkr':(5,81),'spares_used_kpkr':(5,83),'variable_cost_kpkr':(5,109),'fx_pkr_usd':(3,11)}
    hist=[]; lineage=[]
    for y,col in zip(range(2022,2032),'CDEFGHIJKL'):
        row={'fy':y,'status':'Workbook historical' if y<=2026 else 'Student forecast'}
        for key,(i,r) in mapping.items():
            cell=f'{col}{r}';row[key]=sheets[i].get(cell,'');lineage.append({'fy':y,'field':key,'sheet':{3:'Assumptions',5:'Operating Schedules',6:'IS'}[i],'cell':cell,'value':row[key]})
        hist.append(row)
    write('financial.csv',hist);write('financial_lineage.csv',lineage)
else:
    hist=[{k:(v if k=='status' else int(float(v)) if k=='fy' else float(v) if v else None) for k,v in r.items()} for r in read('financial.csv')]
for r in hist:
    for k,v in list(r.items()):
        if v=='':r[k]=None
base=hist[4]; forecast=hist[5]
rng=np.random.default_rng(26335)
# Explicit planning assumption: allocate FY27 workbook combined sales into synthetic cement-equivalent activity.
# Actual dispatch includes clinker; material coefficients are illustrative blended planning proxies, not BOM.
materials=[]
specs=[('Coal – imported','Energy','t',.064,33000,35,1,1),('Coal – local','Energy','t',.045,23000,12,1,0),('Limestone','Raw materials','t',1.28,480,4,1,0),('Gypsum','Raw materials','t',.045,3000,9,1,0),('Clay / shale','Raw materials','t',.16,650,5,0,0),('Iron corrective','Raw materials','t',.025,4200,10,0,0),('50 kg bags','Packaging','bag',13.5,54,10,1,0),('Grinding media','Spares','kg',.035,235,30,0,1),('Refractory bricks','Spares','kg',.055,350,45,1,1),('Bearing assemblies','Spares','unit',.00007,180000,40,1,1),('Lubricants','Spares','L',.022,780,18,0,0),('Filter bags','Spares','unit',.00045,6500,25,0,1)]
local=forecast['local_kt']/forecast['dispatch_kt']; karachi=local*.49+(1-local)*.77
for plant,share in [('Karachi',karachi),('Pezu',1-karachi)]:
 for i,(name,cat,unit,bom,price,lead,crit,imp) in enumerate(specs):
    daily=forecast['dispatch_kt']*1000/365*share*bom; sigma=daily*.18; ss=1.65*sigma*math.sqrt(lead); rop=daily*lead+ss
    ratio=[.62,1.34,1.42,.87,1.95,1.17,.73,2.4,.91,.57,2.15,1.8][(i+(2 if plant=='Pezu' else 0))%12]
    materials.append(dict(id=f'{plant[0]}{i+1:02}',plant=plant,name=name,category=cat,unit=unit,bom=bom,price=price,lead=lead,critical=crit,imported=imp,daily=round(daily,5),sigma=round(sigma,5),stock=round(rop*ratio,3),annual_value=round(daily*365*price,2)))
order=sorted(materials,key=lambda m:-m['annual_value']);tot=sum(m['annual_value'] for m in order);cum=0
for m in order:
    m['abc']='A' if cum/tot<.8 else 'B' if cum/tot<.95 else 'C';cum+=m['annual_value']
write('materials.csv',materials)
sup=[]
for i in range(18):
 sup.append(dict(id=f'S{i+1:02}',name=f'Supplier {i+1:02}',region='Imported' if i%3==0 else 'Domestic',reliability=round(float(rng.uniform(.65,.97)),3),quality=round(float(rng.uniform(.95,.999)),3),terms=int(rng.choice([30,45,60])),discount=round(float(rng.choice([0,.005,.01,.02])),3)))
write('suppliers.csv',sup)
features=['imported','promised_days','prior_otd','congestion','quantity_ratio','critical']
start=dt.date(2025,7,1); asof=dt.date(2026,12,16)
def make_po(i,opened=False):
 m=materials[int(rng.integers(len(materials)))]; eligible=[s for s in sup if (s['region']=='Imported')==bool(m['imported'])];s=eligible[int(rng.integers(len(eligible)))];lead=max(3,int(m['lead']+rng.integers(-3,5))); qratio=float(rng.uniform(.5,2.2));qty=round(m['daily']*lead*.18*qratio,3); congestion=int(rng.random()<.28); prior=s['reliability']; p=1/(1+math.exp(-(-2.1+1.05*m['imported']+.026*lead+5.2*(1-prior)+1.3*congestion+.5*(qratio-1)+.25*m['critical']))); late=int(rng.random()<p);delay=int(rng.integers(1,14)) if late else -int(rng.integers(0,3));
 if opened: date=asof-dt.timedelta(days=int(rng.integers(0,lead+9)))
 else: date=start+dt.timedelta(days=int(rng.integers(0,400)))
 due=date+dt.timedelta(days=lead); actual=due+dt.timedelta(days=delay)
 price=round(m['price']*float(rng.uniform(.94,1.12)),2)
 return dict(id=f'PO-{i:04}',material=m['id'],supplier=s['id'],plant=m['plant'],category=m['category'],order_date=str(date),due=str(due),receipt='' if opened else str(actual),status='Open' if opened else 'Closed',quantity=qty,unit_price=price,standard_price=m['price'],value=round(qty*price,2),pr_to_po_days=int(rng.integers(1,12)),quality_pass='' if opened else int(rng.random()<s['quality']),imported=m['imported'],promised_days=lead,prior_otd=prior,congestion=congestion,quantity_ratio=round(qratio,4),critical=m['critical'],late='' if opened else late)
closed=sorted([make_po(i) for i in range(1,1201)],key=lambda p:p['order_date']);openpo=[make_po(i,True) for i in range(1201,1321)]
cut=dt.date(2026,4,1);train=[p for p in closed if p['receipt']<str(cut)];test=[p for p in closed if p['order_date']>=str(cut)];purged=len(closed)-len(train)-len(test)
def X(rows):return [[p[f] for f in features] for p in rows]
model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=26335));model.fit(X(train),[p['late'] for p in train]);prob=model.predict_proba(X(test))[:,1];y=[p['late'] for p in test];threshold=.60;pred=prob>=threshold;tn,fp,fn,tp=map(int,confusion_matrix(y,pred,labels=[0,1]).ravel()); sc,lr=model.steps[0][1],model.steps[1][1];coefs=lr.coef_[0]/sc.scale_;inter=float(lr.intercept_[0]-np.dot(coefs,sc.mean_));metrics=dict(train=len(train),test=len(test),purged=purged,threshold=threshold,accuracy=accuracy_score(y,pred),precision=precision_score(y,pred,zero_division=0),recall=recall_score(y,pred,zero_division=0),f1=f1_score(y,pred,zero_division=0),auc=roc_auc_score(y,prob),tn=tn,fp=fp,fn=fn,tp=tp,features=features,coef=coefs.tolist(),intercept=inter,split=str(cut),majority=max(sum(y),len(y)-sum(y))/len(y))
for p,pr in zip(openpo,model.predict_proba(X(openpo))[:,1]):p['risk']=round(float(pr),6)
write('historical_pos.csv',closed);write('open_pos.csv',openpo);write('test_predictions.csv',[dict(id=p['id'],actual=p['late'],probability=round(float(pr),6),predicted=int(pr>=threshold)) for p,pr in zip(test,prob)])
# Transparent rolling one-year-ahead naive baseline; no leakage, tiny annual sample.
back=[dict(fy=int(hist[i]['fy']),actual=hist[i]['dispatch_kt'],forecast=hist[i-1]['dispatch_kt']) for i in range(1,5)]
for r in back:r['ape']=abs(r['actual']-r['forecast'])/r['actual'];r['abs_error']=abs(r['actual']-r['forecast'])
write('forecast_backtest.csv',back)
# Actual annual-report anchors, no extrapolation of quarterly results.
public={'fy26_capacity_kt':15600,'q1fy27_dispatch_kt':2640,'q1fy26_dispatch_kt':2447,'fy25_solar_mw':74.3,'fy25_wind_mw':28.8,'fy25_whr_mw':56,'fy25_renewable_share':.55,'future_capacity_kt':18800}
# Synthetic network lanes: shares, costs and emissions factors not company reported.
lanes=[dict(plant='Karachi',market='South domestic',share=.36,km=180,cost=15,mode='Road',co2=.09),dict(plant='Karachi',market='Sea export – port',share=.20,km=45,cost=18,mode='Road to port',co2=.09),dict(plant='Pezu',market='North domestic',share=.38,km=250,cost=14,mode='Road',co2=.09),dict(plant='Pezu',market='Regional export / alternative',share=.06,km=370,cost=15,mode='Road',co2=.09)]
write('network_lanes.csv',lanes)
assert abs(sum(x['share'] for x in lanes)-1)<1e-8 and len(set(p['id'] for p in closed+openpo))==1320
assert all(p['material'] in {m['id'] for m in materials} and p['supplier'] in {s['id'] for s in sup} for p in closed+openpo)
assert all(p['receipt']<str(cut) for p in train) and all(p['order_date']>=str(cut) for p in test)
assert abs(base['local_kt']+base['export_kt']-base['dispatch_kt'])<.01
payload=dict(fin=hist,materials=materials,suppliers=sup,closed=closed,orders=openpo,metrics=metrics,backtest=back,public=public,lanes=lanes,asof=str(asof))
(ROOT/'data'/'model_metrics.json').write_text(json.dumps(metrics,indent=2));(ROOT/'data'/'payload.json').write_text(json.dumps(payload,separators=(',',':'),allow_nan=False));
if (ROOT/'models'/'dashboard_template.html').exists():
 (ROOT/'index.html').write_text((ROOT/'models'/'dashboard_template.html').read_text().replace('/*__DATA__*/',json.dumps(payload,separators=(',',':'),allow_nan=False)))
print('FY26',base['dispatch_kt'],base['revenue_kpkr'],'FY27',forecast['dispatch_kt'],'metrics',metrics)
