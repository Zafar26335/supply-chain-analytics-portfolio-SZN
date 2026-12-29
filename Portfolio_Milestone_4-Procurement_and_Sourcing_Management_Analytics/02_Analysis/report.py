from pathlib import Path
import pandas as pd
import json,textwrap,csv
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
R=Path(__file__).resolve().parents[1]
D=R/'01_Data';V=R/'03_Dashboards';G=R/'04_Reports'
read=lambda k:pd.read_csv(D/(k+'.csv'))
f=read('p2p_po_line_fact');a=read('dashboard_month_supplier');s=read('scenario_results');score=read('supplier_scorecard')
ncr=read('ncr_cases');inv=read('invoice_lines');pay=read('payment_allocations');cn=read('credit_debit_notes')
notice="Illustrative model built from public information and synthetic data. Not company internal data."
repo="https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN"
navy,teal,clay='#12333e','#007f73','#bd6036'
money=lambda x:f"PKR {x/1e6:,.2f}m"
base=s[s.policy=='Baseline'].set_index('scenario');pro=s[s.policy!='Baseline'].set_index('scenario')
delta=base.total_cost-pro.total_cost
best=score.sort_values('committed',ascending=False).iloc[0]
gap=(base.loc['Base','service_penalty']-pro.loc['Base','service_penalty'])
nonservice=(pro.loc['Base','total_cost']-pro.loc['Base','service_penalty'])-(base.loc['Base','total_cost']-base.loc['Base','service_penalty'])
threshold=.09*nonservice/gap
parts=a.groupby('item').sum(numeric_only=True)
monthly=a.groupby('month').sum(numeric_only=True)
roles=[
 ('Procurement Manager','Recover discounts and investigate repeat mismatches','Leakage after credits',money(f.leakage.sum()),'Occupied contract lines',f'{f.on_contract.mean():.1%}','Invoice mismatches',f'{f.mismatches.sum():,}','leakage','Residual leakage (PKR m)','mismatch','Invoice mismatches by item','Check the PO discount and accepted quantity before paying each flagged invoice.'),
 ('COO','Trace supply delays to the material and supplier','Due-line OTIF',f'{f.otif.mean():.1%}','Unreceived PO lines',f'{(f.pending>0).sum():,}','Open quality cases',str(ncr.closed.isna().sum()),'otif','OTIF (%)','pending_lines','Unreceived lines by item','Expedite uncovered orders and review material quality with the responsible supplier.'),
 ('CEO','Test the cost of a second source against outage exposure','Committed spend',money(f.committed.sum()),'Top supplier share',f'{best.committed/f.committed.sum():.1%}','Base modeled benefit',money(delta.Base),'committed','PO commitments (PKR m)','committed','Commitments by item (PKR m)','Pilot the fuel alternate and invoice controls. Validate alternate capacity and service before increasing its allocation.')]
roles[0]=tuple('Contract compliance' if x=='Occupied contract lines' else x for x in roles[0])
with PdfPages(V/'Dashboard_Previews.pdf') as pdf:
 for role,title,k1,v1,k2,v2,k3,v3,metric,yl,rank,xl,action in roles:
    fig=plt.figure(figsize=(13.4,7.4))
    fig.text(.065,.945,role.upper()+'   /   LUCKY CEMENT · PROCUREMENT',color=teal,weight='bold')
    fig.text(.065,.885,title,fontsize=23,color=navy,weight='bold')
    for i,(k,v) in enumerate([(k1,v1),(k2,v2),(k3,v3)]):
        fig.text(.065+i*.30,.80,k,fontsize=10);fig.text(.065+i*.30,.744,v,color=teal,fontsize=22,weight='bold')
    left=fig.add_axes([.085,.255,.44,.39]);right=fig.add_axes([.66,.255,.275,.39])
    y=100*monthly.otif_count/monthly.eligible if metric=='otif' else monthly[metric]/1e6
    left.plot(range(len(y)),y,color=teal,lw=2.5);left.set_title('Monthly pattern by PO issue month',loc='left')
    left.set_xticks(range(0,len(y),6),y.index[::6],rotation=20);left.set_ylabel(yl)
    if role=='CEO':
        rank_values=(delta/1e6).sort_values();xl='Modeled cost reduction (PKR m)';right.set_title('Does the policy survive each stress?',loc='left',fontsize=11)
    else:
        rank_values=parts[rank].sort_values().tail(5);right.set_title(xl,loc='left',fontsize=11)
    right.barh(rank_values.index,rank_values,color=clay);right.set_xlabel(xl if role=='CEO' else 'Count')
    for ax in [left,right]:
        ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.14)
    fig.text(.065,.115,textwrap.fill(action,128),fontsize=10,weight='bold',color=navy);fig.text(.065,.046,notice,fontsize=9)
    pdf.savefig(fig);fig.savefig(V/(role.replace(' ','_')+'.png'),dpi=145);plt.close(fig)
facts={'a':json.loads(a.to_json(orient='records')),'s':json.loads(s.to_json(orient='records'))}
(V/'Procurement_Dashboards.html').write_text((R/'02_Analysis/dashboard.html').read_text().replace('__FACTS__',json.dumps(facts,separators=(',',':'))))
repo_line=f'<link href="{repo}">{repo}</link>'
memo=[
 ('Decision',f'Pilot a second qualified fuel source for 30% of commitments currently awarded to {best.supplier}. Combine the sourcing pilot with a pre-payment check of accepted quantity and agreed discounts. The supplier aliases and performance are synthetic.'),
 ('What drives the case',f'{best.supplier} accounts for {best.committed/f.committed.sum():.1%} of committed spend. Across the full transaction history, outstanding unrecovered quantity and discount exceptions total {money(f.leakage.sum())}. Overdue payable balances at the cut-off total {money(f.overdue_gross.sum())}, including modeled tax.'),
 ('Trade-off',f'On the {int(base.loc["Base","scope_lines"]):,} due lines in the comparison, the pilot lowers total modeled cost by {money(delta.Base)} over the full 36-month cohort. It adds a 2.5% premium on shifted volume and assumes 94% alternate OTIF. Under these fixed assumptions the base cost advantage reverses if the missed-service penalty is below {threshold:.1%} of affected order value. Test this assumption with actual lost-output or expedite costs.'),
 ('Execution', 'Procurement should quote and qualify the alternate, then enforce the agreed discount at invoice matching. Plant operations should check promised versus actual lead times and verify the NCR closure evidence. Finance should review aged unpaid balances and reconcile credits before releasing settlement.'),
 ('Evidence needed','Obtain actual fuel assays and landed prices, carrier lead times, PO release sizes, invoice terms, discount amendments, overdue balances and the cost of interrupted kiln operations before committing real spend.')]
styles=getSampleStyleSheet();story=[Paragraph('Lucky Cement | Sourcing decision',styles['Title']),Paragraph('MGT-353 · Milestone 4 · Ordinary Portland Cement, 50 kg',styles['BodyText']),Spacer(1,10)]
t=Table([['36-month modeled cost','Baseline','Pilot'],*[ [k,money(base.loc[k,'total_cost']),money(pro.loc[k,'total_cost'])] for k in ['Base','Supplier failure','FX +15%']]],colWidths=[189,145,145])
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(navy)),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#e9f4f2')])]))
story.append(t)
for title,p in memo:story.extend([Paragraph(title,styles['Heading3']),Paragraph(p,styles['BodyText'])])
story.extend([Spacer(1,10),Paragraph(notice,styles['BodyText']),Paragraph(repo_line,styles['BodyText'])])
SimpleDocTemplate(str(G/'Management_Recommendation.pdf'),pagesize=A4,topMargin=40,bottomMargin=40).build(story)
# Independent calculations from raw events using separate joins rather than the prepared fact.
po=read('po_lines');gr=read('grn_lines');ih=read('invoice_headers').set_index('invoice')
lookup=po.set_index('po_line')
recalc=(po.qty*po.unit_price_pkr*(1-po.agreed_discount)).round(2).sum()
assert abs(recalc-f.committed.sum())<1
net=inv.net_pkr.sum()-cn.net_credit_pkr.sum(); assert abs(net-(f.invoiced_net-f.credit_net).sum())<.02
gross=inv.groupby('invoice').gross_pkr.sum().sub(cn.assign(amount=cn.net_credit_pkr+cn.tax_credit_pkr).groupby('invoice').amount.sum(),fill_value=0).sub(pay.groupby('invoice').allocated_pkr.sum(),fill_value=0)
late=gross[ih.due_date.reindex(gross.index)<'2026-09-30'].clip(lower=0).sum();assert abs(late-f.overdue_gross.sum())<.05
(G/'Independent_Checks.md').write_text(f"""# Independent recomputation

1. Sum quantity × original PO price × (1 − contract discount), rounded per release: PKR {recalc:,.2f}.
2. Recompute net billed spend after net credits from invoice and note tables: PKR {net:,.2f}.
3. For invoices due before 30 September 2026, subtract gross credits and allocated cash from gross invoice amount, floor each open balance at zero and sum: PKR {late:,.2f} overdue.

Each result reconciles to the PO-line fact within PKR 1. First test permits cent-rounding differences on independently rounded line amounts.
""")
with (G/'data_dictionary.csv').open('w',newline='') as stream:
    w=csv.writer(stream);w.writerow(['table','field','type','meaning_or_unit'])
    special={'leakage':'Unrecovered pretax quantity/discount mismatch PKR','otif':'Full accepted quantity by promise on due line; null if not due','eligible':'Promise reached by cut-off','qty':'Order release quantity in item UOM','lead_variance_days':'Receipt completion minus promised date in calendar days','pending':'Ordered less physically received in item UOM','paid_gross':'Cash including modeled tax','realised_savings':'Reference value of accepted goods in billed receipts less net invoice value after credits','ppv':'Ordered units times gross PO price minus benchmark per unit','overdue_gross':'Gross open balance on overdue invoices','pr_to_po_days':'PR creation to PO issue in calendar days'}
    for file in sorted(D.glob('*.csv')):
        df=pd.read_csv(file,nrows=15)
        for col in df:w.writerow([file.stem,col,str(df[col].dtype),special.get(col,col.replace('_',' '))])
print('BASE SAVINGS',money(delta.Base),'OUTAGE SAVINGS',money(delta['Supplier failure']),'LEAKAGE',money(f.leakage.sum()),'OVERDUE',money(late),'BREAK EVEN',threshold)
