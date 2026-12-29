"""Rebuild illustrative Lucky Cement P2P records and sourcing scenarios."""
from pathlib import Path
from collections import defaultdict
from datetime import date,timedelta
import numpy as np
import pandas as pd
import math
R=Path(__file__).resolve().parents[1]
D=R/'01_Data'
rng=np.random.default_rng(42)
tables=defaultdict(list)
def row(table,**fields):tables[table].append(fields)
def read(name):return pd.read_csv(R/'00_BOM'/f'{name}.csv')
def add(d,n):return d+timedelta(days=int(n))
def money(v):return round(float(v),2)
def out(name,frame):
    frame.to_csv(D/f'{name}.csv',index=False)
    return frame
cut=date(2026,9,30)
master=read('material_master').set_index('item_id')
bom=read('bom_lines').set_index('component_id').gross_usage
rates={k:bom[k]*bom.CLINKER for k in ['LIME','CLAY','IRON']}
rates.update(BAG=bom.BAG,GYPSUM=bom.GYPSUM,FUEL=bom.CLINKER*.11)
monthly=pd.read_csv(R/'inputs/production_plan.csv').assign(month=lambda x:x.date.str[:7]).groupby('month').good_bags.sum()
items=list(rates)+['FILTER','NOZZLE','HAUL']
machines={'LIME':'CRUSHER','CLAY':'RAW-MILL','IRON':'RAW-MILL','BAG':'PACKER','GYPSUM':'FINISH-MILL','FUEL':'KILN','FILTER':'FINISH-MILL','NOZZLE':'PACKER','HAUL':'CRUSHER'}
def category(k):return 'Haulage service' if k=='HAUL' else master.at[k,'material_class']
for k in items:
    value=420 if k=='HAUL' else float(master.at[k,'cost_base_pkr'])
    lt=4 if k=='HAUL' else int(master.at[k,'lead_base_days'])
    row('materials_machines',item=k,category=category(k),equipment=machines[k],uom='tonne hauled' if k=='HAUL' else master.at[k,'uom'],reference_price=value,nominal_days=lt,bom_version='1.0')
    for j in range(3):
        sid=f'{k}-S{j+1}'
        imp=k in ['FUEL','FILTER','NOZZLE','IRON'] and j!=2
        row('supplier_master',supplier=sid,alias=f'{k} source {j+1}',item=k,origin='Import' if imp else 'Domestic',currency='USD' if imp else 'PKR',qualified=True,tier=j+1,terms_days=[30,45,30][j],quality_profile=['standard','preferred','backup'][j])
        row('contracts_price_agreements',contract='C-'+sid,supplier=sid,item=k,effective_from='2023-09-01',effective_to='2026-10-31',benchmark_pkr=value,discount_threshold_units=10 if k in ['FILTER','NOZZLE'] else 1500,discount_rate=.03,terms_days=[30,45,30][j],agreement_type='Blanket call-off',tax_assumption=.10)
for dept,owner in [('Production','Materials planner'),('Maintenance','Reliability planner'),('Logistics','Quarry dispatcher')]:
    row('company_sites_departments',site='KHI',department=dept,owner_role=owner,plant='Karachi modeled procurement scope',product='OPC50')
out('product_bom',read('bom_lines').reset_index(drop=True))
groups=[]
for month,bags in monthly.items():
    for k in items:
        req=math.ceil(bags*rates[k]) if k in rates else (math.ceil(bags*rates['LIME']/1000) if k=='HAUL' else int(rng.integers(16,44) if k=='FILTER' else rng.integers(4,12)))
        groups.append((month,k,int(bags),req))
# Allocation of releases reflects category frequency and month volume; aggregate requirements are conserved.
weights=np.array([{'LIME':8,'CLAY':4,'IRON':2,'BAG':4,'GYPSUM':4,'FUEL':5,'FILTER':.23,'NOZZLE':.1,'HAUL':6}[k]*b for m,k,b,q in groups])
nlines=np.ones(len(groups),dtype=int)+rng.multinomial(10000-len(groups),weights/weights.sum())
po_count=0
for (month,k,bags,req),count in zip(groups,nlines):
    assert count<=req
    quantities=1+rng.multinomial(req-count,rng.dirichlet(np.full(count,4.)))
    row('requirements_bridge',month=month,item=k,good_bags=bags,requirement=req,po_lines=count,basis='BOM gross usage' if k in rates else ('Quarry tonnes to haul' if k=='HAUL' else 'Maintenance plan'))
    ref=420 if k=='HAUL' else float(master.at[k,'cost_base_pkr'])
    lt=4 if k=='HAUL' else int(master.at[k,'lead_base_days'])
    for qty in quantities:
        qty=int(qty);po_count+=1
        line=f'L{po_count:05d}';po='PO'+line;pr='PR'+line;rf='RF'+line
        start=date.fromisoformat(month+'-01')
        issued=add(start,rng.integers(0,pd.Period(month).days_in_month))
        approved=add(issued,-1);opened=add(approved,-int(rng.integers(6,15)));pr_approved=add(opened,2);closed=add(approved,-1)
        dept='Maintenance' if k in ['FILTER','NOZZLE'] else ('Logistics' if k=='HAUL' else 'Production')
        required=add(issued,lt+2)
        competitive=rng.random()<.68
        invited=list(rng.choice(3,size=int(rng.integers(2,4)),replace=False)) if competitive else [int(rng.choice(3,p=[.66,.23,.11]))]
        offers=[]
        for j in invited:
            sid=f'{k}-S{j+1}';imp=k in ['FUEL','FILTER','NOZZLE','IRON'] and j!=2
            fx=280+7*math.sin((issued.toordinal()%365)*2*math.pi/365) if imp else 1
            price=round(ref*[.94,.98,1.035][j]*rng.uniform(.96,1.045)*(fx/280 if imp else 1),4)
            tech=float(rng.uniform(78,93)+j*2)
            offers.append((j,sid,price,tech,imp,fx))
        best=min(o[2] for o in offers)
        scores=[]
        for j,sid,price,tech,imp,fx in offers:
            score=.7*100*best/price+.3*tech
            row('supplier_bids',bid=rf+sid,rfq=rf,supplier=sid,bid_date=add(closed,-1),bid_currency='USD' if imp else 'PKR',quoted_native=price/fx,fx_pkr=fx,quoted_pkr=price,valid_days=30)
            row('bid_evaluations',bid=rf+sid,rfq=rf,technical_score=tech,commercial_score=100*best/price,weighted_score=score,technical_weight=.30)
            scores.append(score)
        j,sid,price,tech,imp,fx=offers[int(np.argmax(scores))]
        off=rng.random()<.055
        discount=.03 if not off and qty>=(10 if k in ['FILTER','NOZZLE'] else 1500) else 0
        promise=add(issued,lt+(2 if imp else 0));terms=[30,45,30][j]
        row('pr_headers',pr=pr,site='KHI',department=dept,created=opened,requester_role=dept+' planner')
        row('pr_lines',pr_line='R'+line,pr=pr,item=k,requested_qty=qty,required_by=required,production_month=month,bom_version='1.0',equipment=machines[k])
        row('pr_approvals',approval='AP'+pr,pr=pr,approval_date=pr_approved,decision='Approved',approver_role='Budget owner')
        row('rfq_events',rfq=rf,pr_line='R'+line,method='Competitive RFQ' if competitive else 'Single-source quotation',issue_date=pr_approved,close_date=closed,bids_received=len(offers))
        row('sourcing_awards',award='A'+line,rfq=rf,bid=rf+sid,supplier=sid,award_date=closed,award_basis='Highest weighted score')
        row('po_headers',po=po,site='KHI',supplier=sid,issue_date=issued,order_currency='PKR',terms_days=terms)
        row('po_lines',po_line=line,po=po,pr_line='R'+line,award='A'+line,item=k,bom_version='1.0',qty=qty,reference_pkr=ref,unit_price_pkr=price,contract=None if off else 'C-'+sid,promised=promise,agreed_discount=discount)
        row('po_approval_history',po=po,approval_id='AP'+po,approval_date=approved,approval_role='Purchasing manager',status='Released')
        received=accepted=rejected=invqty=billgood=0
        net=tax=credit=paid=overdue=leak=0.
        inv_count=bad_count=ncr=0;last=None
        split=rng.random()<.23 and qty>=2
        lots=[qty//2,qty-qty//2] if split else [qty]
        delta=int(rng.integers(-2,4))+(int(rng.integers(3,8)) if rng.random()<.13 else 0)
        for idx,lot in enumerate(lots):
            g=line+str(idx); arrival=add(promise,delta+idx*3);asn=add(arrival,-1)
            if asn<=cut:row('shipments_asn',asn='AS'+g,po_line=line,ship_date=max(issued,asn),expected_arrival=arrival,advised_qty=lot,origin_type='Import' if imp else 'Domestic')
            if arrival>cut:continue
            last=arrival;received+=lot
            fail=rng.random()<(.045 if j!=1 else .022)
            rej=max(1,int(lot*rng.uniform(.015,.10))) if fail else 0
            good=lot-rej;accepted+=good;rejected+=rej
            row('grn_headers',grn='G'+g,site='KHI',receipt_date=arrival,warehouse='KHI receiving')
            row('grn_lines',grn_line='GL'+g,grn='G'+g,po_line=line,asn='AS'+g,received_qty=lot,accepted_qty=good,rejected_qty=rej)
            row('quality_inspections',inspection='QI'+g,grn_line='GL'+g,inspection_date=arrival,inspected_qty=lot,accept_qty=good,reject_qty=rej,disposition='Segregate' if rej else 'Release')
            if rej:
                ncr+=1
                resp=add(arrival,int(rng.integers(1,5)));resolved=add(resp,int(rng.integers(3,15)))
                defect={'BAG':'Seam integrity below assumed tolerance','FUEL':'Calorific value below specification','HAUL':'Load documentation mismatch','FILTER':'Dimensions outside tolerance','NOZZLE':'Fit check failed'}.get(k,'Moisture or composition outside modeled tolerance')
                row('ncr_cases',ncr='N'+g,inspection='QI'+g,supplier=sid,defect=defect,raised=arrival,notified=arrival,acknowledged=resp if resp<=cut else None,corrective_action='Supplier corrective review and replacement agreement' if resp<=cut else 'Awaiting response',closed=resolved if resolved<=cut else None,resolution_days=(resolved-arrival).days if resolved<=cut else None)
                row('supplier_communications',communication='MSG'+g,ncr='N'+g,channel='Supplier portal',sent=arrival,response_date=resp if resp<=cut else None,response_text='Acknowledged; segregate affected lot' if resp<=cut else None)
            billed=add(arrival,int(rng.integers(1,8)))
            if billed>cut or not good:continue
            iq=lot if rej and rng.random()<.30 else good
            actual_d=discount*(.5 if rng.random()<.16 else 1)
            line_net=money(iq*price*(1-actual_d));line_tax=money(line_net*.10)
            gap=money(max(0,line_net-good*price*(1-discount)))
            credit_day=add(billed,10);cn=money(gap*.75) if gap>.02 and credit_day<=cut and rng.random()<.62 else 0
            invoice='I'+g;due=add(billed,terms)
            row('invoice_headers',invoice=invoice,supplier=sid,invoice_date=billed,due_date=due,payment_terms_days=terms,invoice_currency='PKR')
            row('invoice_lines',invoice_line='IL'+g,invoice=invoice,grn_line='GL'+g,po_line=line,billed_qty=iq,unit_price=price,agreed_discount=discount,actual_discount=actual_d,net_pkr=line_net,tax_pkr=line_tax,gross_pkr=money(line_net+line_tax))
            if gap>.02:
                bad_count+=1
                row('three_way_match_exceptions',exception='EX'+g,invoice_line='IL'+g,po_line=line,grn_line='GL'+g,qty_variance=iq-good,discount_gap=discount-actual_d,exception_pkr=gap,reason='Quantity or discount mismatch')
            if cn:row('credit_debit_notes',note='CN'+g,invoice=invoice,issue_date=credit_day,type='Credit',net_credit_pkr=cn,tax_credit_pkr=money(cn*.1))
            payable=money(line_net+line_tax-cn-money(cn*.1))
            paymentday=max(credit_day if cn else billed,add(due,int(rng.integers(-7,20))))
            chunks=[money(payable*.6)] if rng.random()<.20 else [payable]
            if len(chunks)==1 and chunks[0]<payable:chunks.append(money(payable-chunks[0]))
            pay=0
            for a,amount in enumerate(chunks):
                day=add(paymentday,a*16)
                if day<=cut:
                    pid='P'+g+str(a);pay+=amount
                    row('payment_headers',payment=pid,vendor=sid,paid_date=day,method='Bank transfer',currency='PKR',payment_pkr=amount)
                    row('payment_allocations',allocation='AL'+pid,payment=pid,invoice=invoice,invoice_line='IL'+g,allocated_pkr=amount)
            inv_count+=1;invqty+=iq;billgood+=good;net+=line_net;tax+=line_tax;credit+=cn;paid+=pay
            overdue+=max(0,payable-pay) if due<cut else 0
            leak+=max(0,gap-cn)
        committed=money(qty*price*(1-discount))
        row('p2p_po_line_fact',po_line=line,po=po,item=k,supplier=sid,department=dept,category=category(k),month=month,site='KHI',equipment=machines[k],origin='Import' if imp else 'Domestic',uom='t' if k=='HAUL' else master.at[k,'uom'],qty=qty,received=received,accepted=accepted,rejected=rejected,pending=qty-received,price=price,reference=ref,discount=discount,committed=committed,invoiced_net=money(net),invoice_tax=money(tax),credit_net=money(credit),paid_gross=money(paid),overdue_gross=money(overdue),billed_qty=invqty,billed_accepted_qty=billgood,invoice_count=inv_count,mismatches=bad_count,ncr=ncr,leakage=money(leak),negotiated_savings=money(qty*ref-committed),realised_savings=money(billgood*ref-(net-credit)),ppv=money((price-ref)*qty),pr_to_po_days=(issued-opened).days,rfq_days=(closed-pr_approved).days,bids=len(offers),on_contract=int(not off),eligible=int(promise<=cut),otif=int(received==qty and accepted==qty and last is not None and last<=promise) if promise<=cut else None,lead_days=(last-issued).days if received==qty else None,lead_variance_days=(last-promise).days if received==qty else None)
for k,v in tables.items():
    out(k,pd.DataFrame(v).assign(provenance='SYNTHETIC' if k!='p2p_po_line_fact' else 'DERIVED from synthetic events'))
f=pd.DataFrame(tables['p2p_po_line_fact'])
assert len(f)==10000 and f.po_line.is_unique
assert (f.qty==f.received+f.pending).all() and (f.received==f.accepted+f.rejected).all()
assert all(f.groupby(['month','item']).qty.sum().sort_index()==pd.DataFrame(tables['requirements_bridge']).set_index(['month','item']).requirement.sort_index())
def df(k):return pd.DataFrame(tables[k])
checks=[]
def check(label,ok):
    assert ok,label
    checks.append((label,'PASS'))
for child,ck,parent,pk in [('po_lines','pr_line','pr_lines','pr_line'),('pr_lines','pr','pr_headers','pr'),('supplier_bids','rfq','rfq_events','rfq'),('sourcing_awards','bid','supplier_bids','bid'),('po_lines','award','sourcing_awards','award'),('grn_lines','po_line','po_lines','po_line'),('invoice_lines','grn_line','grn_lines','grn_line'),('payment_allocations','invoice','invoice_headers','invoice'),('ncr_cases','inspection','quality_inspections','inspection')]:
    check(child+' → '+parent,df(child)[ck].isin(df(parent)[pk]).all())
for label,actual,expected in [('Invoice net',f.invoiced_net.sum(),df('invoice_lines').net_pkr.sum()),('Cash paid',f.paid_gross.sum(),df('payment_allocations').allocated_pkr.sum()),('Net credits',f.credit_net.sum(),df('credit_debit_notes').net_credit_pkr.sum()),('Accepted quantity',f.accepted.sum(),df('grn_lines').accepted_qty.sum())]:
    check(label+' reconciles',abs(actual-expected)<.02)
check('PO release volume equals monthly BOM and maintenance requirements',True)
check('10,000 unique lines and receipt balance',True)
check('Payments before cutoff',df('payment_headers').paid_date.max()<=cut)
check('Three way exceptions exceed tolerance',df('three_way_match_exceptions').exception_pkr.min()>.02)
pd.DataFrame(checks,columns=['test','result']).to_csv(R/'04_Reports/validation.csv',index=False)
agg={'lines':('po_line','count'),'committed':('committed','sum'),'invoice_net':('invoiced_net','sum'),'credits':('credit_net','sum'),'paid':('paid_gross','sum'),'overdue':('overdue_gross','sum'),'eligible':('eligible','sum'),'otif_count':('otif','sum'),'ncr':('ncr','sum'),'mismatch':('mismatches','sum'),'leakage':('leakage','sum'),'pending_lines':('pending',lambda x:(x>0).sum()),'negotiated':('negotiated_savings','sum'),'realised':('realised_savings','sum'),'lead_variance':('lead_variance_days','mean'),'cycle_days':('pr_to_po_days','mean'),'bids':('bids','mean'),'compliance':('on_contract','mean')}
a=f.groupby(['month','item','supplier','category'],as_index=False).agg(**agg)
out('dashboard_month_supplier',a)
score=f.groupby(['supplier','item'],as_index=False).agg(**agg)
score['otif']=score.otif_count/score.eligible
score['share_of_item']=score.committed/score.groupby('item').committed.transform('sum')
score['segment']=np.select([score.share_of_item.ge(.5),score.otif.lt(.55)],['Concentration priority','Performance watch'],'Qualified alternative')
out('supplier_scorecard',score)
# Paired order-level forward stress tests using the same fulfilled/in-full historical lead time population.
hist=f[f.eligible.eq(1)].copy()
leader=score.sort_values('committed',ascending=False).iloc[0].supplier
results=[]
for scenario in ['Base','Supplier failure','FX +15%','Material cost +12%','Defect rate doubles','Promised lead +25%']:
    for improved in [False,True]:
        imp=hist.origin.eq('Import');affected=hist.supplier.eq(leader)
        switch=.30*affected.astype(float) if improved else 0*affected.astype(float)
        premium=hist.committed*switch*.025
        price_shock={'FX +15%':.15*imp,'Material cost +12%':.12*~hist.item.eq('HAUL')}.get(scenario,0)
        sourcing=hist.committed*(1+price_shock*(1-switch))+premium
        success=hist.otif.fillna(0).astype(float)
        if scenario=='Supplier failure':success=success*(1-affected.astype(float))
        if scenario=='Defect rate doubles':success=success*(1-(hist.ncr.gt(0).mean()))
        if scenario=='Promised lead +25%':success=success*((hist.lead_days*1.25)<= (hist.lead_days-hist.lead_variance_days)).astype(float)
        service=success*(1-switch)+.94*switch
        penalty=(1-service)*hist.committed*.09
        loss=hist.leakage*(.25 if improved else 1)
        control=hist.committed.sum()*.0006 if improved else 0
        results.append(dict(scenario=scenario,policy='Dual source + invoice control' if improved else 'Baseline',scope_lines=len(hist),supplier_under_stress=leader,procurement_cost=sourcing.sum(),service_penalty=penalty.sum(),leakage=loss.sum(),control_cost=control,total_cost=sourcing.sum()+penalty.sum()+loss.sum()+control,expected_otif=service.mean(),alternate_share_target=.30 if improved else 0))
out('scenario_results',pd.DataFrame(results))
print(len(f),'PO lines',len(checks),'checks',len(tables),'tables',leader)
