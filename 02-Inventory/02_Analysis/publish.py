"""Build dashboard previews, management memo, and a field-level data dictionary."""
from pathlib import Path
import json
import textwrap
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"01_Data"
DASH=ROOT/"03_Dashboards"
DOCS=ROOT/"04_Reports"
def load(stem): return pd.read_csv(D/(stem+".csv"))
scenario=load("scenario_results")
position=load("position_snapshot")
month=load("monthly_dashboard")
exceptions=load("exceptions")
risks=load("production_material_risk")
supplier=load("suppliers_and_lead_times")
config=load("costs_and_policy")
params=load("policy_parameters")
active=position[position.item=="OPC50"]
dealer=scenario[scenario.scope=="Dealer OPC"]
base=dealer[dealer.scenario=="Base"].groupby("policy").sum(numeric_only=True)
base["fill"]=base.fulfilled_units/base.demand_units
base["turns"]=base.usage_value_pkr/base.avg_inventory_pkr
base["days"]=365/base.turns
b,p=base.loc["Baseline"],base.loc["Proposed"]
trend=month[month.item=="OPC50"].groupby(["month","policy"]).sum(numeric_only=True)
trend["fill"]=trend.fulfilled_value/trend.demand_value
case=dealer.groupby(["scenario","policy"]).sum(numeric_only=True)
case["fill"]=case.fulfilled_units/case.demand_units
case=case.unstack("policy")
case["Delta cost PKR"]=case["relevant_cost_pkr"]["Proposed"]-case["relevant_cost_pkr"]["Baseline"]
case["Fill lift pp"]=100*(case["fill"]["Proposed"]-case["fill"]["Baseline"])
labels=["Base","Lead +30%","Volatility +25%","Service 90%","Service 98%","Holding +20%","Supplier disruption"]
navy="#102E3C"; teal="#007F78"; gray="#5C7280"; orange="#C66336"; fog="#F3F7F8"
disclosure="Illustrative model built from public information and synthetic data. Not company internal data."
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"text.color":navy,"axes.labelcolor":navy,"axes.titlecolor":navy})

def canvas(title,subtitle,stats):
    fig=plt.figure(figsize=(13,7.6),facecolor="white")
    fig.text(.07,.94,title,fontsize=24,fontweight="bold")
    fig.text(.07,.895,subtitle,fontsize=11,color=gray)
    for i,(label,value) in enumerate(stats):
        x=.07+.29*i
        fig.text(x,.84,label,fontsize=10,color=gray)
        fig.text(x,.79,value,fontsize=23,fontweight="bold",color=teal)
    fig.text(.07,.045,disclosure,fontsize=9,color=gray)
    return fig
def ax(fig,x,y,w,h):
    a=fig.add_axes([x,y,w,h]); a.grid(axis="y",alpha=.16);a.set_axisbelow(True)
    return a
def action(fig,s):
    fig.text(.07,.10,textwrap.fill(s,120),fontsize=10,fontweight="bold",va="bottom")
def export(fig,name,pdf):
    fig.savefig(DASH/(name+".png"),dpi=150)
    pdf.savefig(fig);plt.close(fig)

def comparison(ax, rows):
    for i,(label,value,color) in enumerate(rows):
        ax.barh(i,value,color=color,height=.56)
        ax.annotate(f"{value:+.1f}",(value,i),xytext=(5 if value>=0 else -5,0),
                    textcoords="offset points",ha="left" if value>=0 else "right",va="center",color=navy)
    ax.set_yticks(range(len(rows)),[r[0] for r in rows])
    ax.invert_yaxis()
    ax.axvline(0,color=navy,linewidth=.8)
    ax.margins(x=.22)

active=active.assign(gap=active.position-active.recommended_rop)
queue=active[active.alert].sort_values(["on_order","gap"])
uncovered=queue[queue.on_order==0]
pending=queue[queue.on_order>0]
holdout=dealer[dealer.scenario=="Base"].groupby(["policy","region"]).sum(numeric_only=True)
ops=holdout["stockout_days"].unstack("policy")
ops["avoided"]=ops.Baseline-ops.Proposed
coo_top=ops.Proposed.idxmax()
stress=case.loc["Supplier disruption"]
avoided_penalty=(b.shortage_exposure_pkr-p.shortage_exposure_pkr)/1e6
extra_other=((p.relevant_cost_pkr-p.shortage_exposure_pkr)-(b.relevant_cost_pkr-b.shortage_exposure_pkr))/1e6
net=(p.relevant_cost_pkr-b.relevant_cost_pkr)/1e6
stock_delta=(p.avg_inventory_pkr-b.avg_inventory_pkr)/1e6
lost_saved=b.lost_units-p.lost_units
threshold=extra_other*1e6/lost_saved
targets=dealer[(dealer.policy=="Proposed") & dealer.scenario.isin(["Service 90%","Service 95%","Service 98%"])].groupby("scenario").sum(numeric_only=True)
targets["fill"]=targets.fulfilled_units/targets.demand_units

with PdfPages(DASH/"Dashboard_Previews.pdf") as pdf:
    fig=canvas(f"{len(queue)} depots are at or below reorder point","INVENTORY MANAGER  /  30 SEPTEMBER 2026 SNAPSHOT  /  DEALER OPC",
               [("No inbound stock",f"{len(uncovered)} depots"),("Inbound stock to confirm",f"{len(pending)} depots"),("Deepest gap to trigger",f"{-queue.gap.min():,} bags")])
    a=ax(fig,.10,.245,.49,.44)
    ranked=queue.iloc[::-1]
    a.barh(ranked.site,-ranked.gap,color=[orange if x==0 else teal for x in ranked.on_order])
    for i,r in enumerate(ranked.itertuples()):
        a.text(-r.gap+3,i,f"{-r.gap:,}  ({r.region})",va="center",fontsize=9)
    a.set_xlim(0,280)
    a.set_title("How far each depot is below the trigger",loc="left",fontsize=11,pad=12)
    a.set_xlabel("Bags below reorder point, after counting inbound stock")
    a=ax(fig,.68,.245,.27,.44)
    a.barh(ranked.site,ranked.closing,height=.55,color=gray,label="On hand")
    a.barh(ranked.site,ranked.on_order,left=ranked.closing,height=.55,color=teal,label="On order")
    a.scatter(ranked.recommended_rop,ranked.site,marker="|",s=235,color=orange,label="ROP")
    a.set_title("What is already on hand or incoming?",loc="left",fontsize=11,pad=12)
    a.set_xlabel("Bags")
    a.legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,-.16),ncol=3,fontsize=8)
    action(fig,f"Review {', '.join(uncovered.site)} first. Confirm receipts for {', '.join(pending.site)} and use each order lot and storage limit to decide whether more stock is needed.")
    export(fig,"01_Inventory_Manager",pdf)

    fig=canvas("Daily review cuts dealer stockouts, but some persist","CHIEF OPERATING OFFICER  /  OCTOBER 2025 TO SEPTEMBER 2026  /  HOLDOUT",
               [("Dealer fill rate",f"{b.fill:.1%} → {p.fill:.1%}"),("Stockout series-days",f"{b.stockout_days:,.0f} → {p.stockout_days:,.0f}"),("Under supplier disruption",f"{stress[('fill','Proposed')]:.1%} fill")])
    a=ax(fig,.085,.25,.50,.44)
    for policy,color in [("Baseline",gray),("Proposed",teal)]:
        s=trend.xs(policy,level="policy")["fill"]
        a.plot(range(len(s)),s,label=policy,color=color,linewidth=2.5,marker="o",markersize=3.5)
    a.set_xticks(range(0,len(s),2),[j[2:] for j in s.index[::2]])
    a.yaxis.set_major_formatter(PercentFormatter(1));a.legend(frameon=False,loc="lower left")
    a.set_title("Service improvement holds across the year",loc="left",fontsize=11,pad=12)
    a=ax(fig,.69,.25,.25,.44)
    residual=ops.Proposed.sort_values(ascending=False).head(5).iloc[::-1]
    a.barh(residual.index,residual,color=[orange if x==coo_top else teal for x in residual.index])
    for i,v in enumerate(residual):
        a.text(v+.12,i,f"{v:.0f}",va="center",fontsize=9)
    a.set_xlim(0,residual.max()+1.3)
    a.tick_params(axis="y",labelsize=8)
    a.set_title("Where dealer stockouts remain",loc="left",fontsize=11,pad=12)
    a.set_xlabel("Proposed stockout series-days · top five regions")
    plant_count=risks[risks.policy=="Proposed"].date.nunique()
    plant_baseline=risks[risks.policy=="Baseline"].date.nunique()
    action(fig,f"Start the receipt review in {coo_top}. The separate plant model flags {plant_baseline} → {plant_count} material-risk dates. Dealer fill excludes plant interruption effects.")
    export(fig,"02_COO",pdf)

    fig=canvas(f"Better service ties up PKR {stock_delta:.1f}m more in stock","CHIEF EXECUTIVE OFFICER  /  12-MONTH HOLDOUT  /  DEALER OPC  /  PKR MILLION",
               [("Average inventory value",f"{b.avg_inventory_pkr/1e6:.1f}m → {p.avg_inventory_pkr/1e6:.1f}m"),
                ("Annual relevant cost",f"{b.relevant_cost_pkr/1e6:.1f}m → {p.relevant_cost_pkr/1e6:.1f}m"),
                ("Lost-bag cost break-even",f"PKR {threshold:.0f} / bag")])
    a=ax(fig,.22,.255,.38,.42)
    comparison(a,[("Modeled shortage penalties",-avoided_penalty,teal),("Other relevant costs",extra_other,orange),("Net relevant cost change",net,navy)])
    a.set_title("What drives the annual cost change",loc="left",fontsize=11,pad=12)
    a.set_xlabel("Proposed minus baseline (PKR million)")
    a=ax(fig,.69,.255,.25,.42)
    x=targets.avg_inventory_pkr/1e6
    y=targets.fill*100
    a.plot(x,y,color=teal,linewidth=2,marker="o")
    for i,name in enumerate(targets.index):
        a.annotate(f"{name.split()[-1]} target\n{y.iloc[i]:.2f}% fill",
                   (x.iloc[i],y.iloc[i]),xytext=(0,-28 if i==2 else 9),
                   textcoords="offset points",ha="center",fontsize=8)
    a.set_xlim(x.min()-1.4,x.max()+1.4)
    a.set_ylim(y.min()-.16,100.14)
    a.set_title("How much stock buys more service?",loc="left",fontsize=11,pad=12)
    a.set_xlabel("Average inventory value (PKR million)")
    a.set_ylabel("Modeled dealer fill rate (%)")
    lower=targets.loc["Service 90%"]
    action(fig,f"If cash is tight, the 90% design target uses PKR {(p.avg_inventory_pkr-lower.avg_inventory_pkr)/1e6:.1f}m less average stock than the 95% option. Verify lost-bag cost before rollout.")
    export(fig,"03_CEO",pdf)

facts={name:frame.to_dict("records") for name,frame in {"scenario":scenario,"position":position,"trend":month,"risks":risks,"suppliers":supplier,"exceptions":exceptions[exceptions.date >= "2025-10-01"].groupby(["series","event","proxy_cause"],as_index=False).size()}.items()}
facts={name:json.loads(pd.DataFrame(rows).to_json(orient="records")) for name,rows in facts.items()}
template=(ROOT/"02_Analysis"/"dashboard_template.html").read_text()
(DASH/"Inventory_Dashboards.html").write_text(template.replace("__DATA__",json.dumps(facts,separators=(",",":"))))
view={
 "demand_daily":("Calendar day × item-location","date + series"),
 "inventory_daily":("Calendar day × item-location","date + series"),
 "replenishment_orders":("Order header","order_id"),
 "replenishment_receipts":("Receipt leg","order_id + line"),
 "sites_and_locations":("Item-location stocking point","series"),
 "costs_and_policy":("Item-location policy and unit costs","series"),
 "suppliers_and_lead_times":("Supplier and item-location KPI roll-up","series"),
 "exceptions":("Exception event per item-location day","date + series + event"),
 "production_plan":("Calendar day, plant model","date"),
 "product_and_bom":("BOM line","bom_id + version + component_id"),
 "policy_parameters":("Item-location training statistics","series"),
 "position_snapshot":("Item-location at closing date","series"),
 "scenario_results":("Scenario × policy × item-location","scenario + policy + series"),
 "monthly_dashboard":("Month × policy × item-location","month + policy + series"),
 "production_material_risk":("Day × policy × component","date + policy + component"),
}
import csv
with (DOCS/"data_dictionary.csv").open("w",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["table","grain","key","field","data_type","definition_or_unit"])
    definitions={"series":"Item ID and stocking site separated by |","on_order":"Outstanding ordered quantity at close, in item UOM","stockout":"1 when any gross demand is unfulfilled","actual_lead_days":"Calendar days from order placement to final delivery","returns_rejected":"Unsalable OPC bag returns excluded from stock","allocated":"Zero by model design, no preallocated inventory","backorders":"Zero by model design, unserved demand is lost","stockouts":"Series-days with any unfilled requirement","pending_supply_stockouts":"Stockout series-days with outstanding on-order supply","good_bags":"Prior-day dealer replenishment orders released into the plant requirement plan","aged_units":"FIFO units held ≥60 dealer days or ≥90 plant days","holding_rate":"Annual holding rate excluding separate storage rate","raw_rop":"Unconstrained trigger before capacity cap","service_target":"Cycle-service planning target for ROP quantile","lost":"Unfilled units in series UOM","fill":"Unit fill rate","unit":"PKR per item UOM","multiple":"Order lot increment in item UOM","moq":"Minimum order quantity in item UOM","hold_rate":"Annual holding rate as a share of unit value","storage_rate":"Annual storage cost as a share of unit value","shortage":"Modeled penalty per unfulfilled unit in PKR","lead":"Nominal calendar lead time","lot":"Order lot in item UOM","z":"Normal quantile for target cycle service","dlt":"Mean demand during lead time","dlt_sd":"Standard deviation of demand during lead time","value":"Closing inventory in PKR"}
    for table,(grain,key) in view.items():
        frame=load(table)
        for col in frame:
            field=definitions.get(col,col.replace("_"," ").capitalize())
            writer.writerow([table,grain,key,col,str(frame[col].dtype),field])

recommended="pilot the daily reorder-point policy" if p.relevant_cost_pkr<b.relevant_cost_pkr and p.fill>b.fill else "pilot only those item-location policies that meet both cost and service criteria"
plant=scenario[(scenario.scope=="Plant inputs")&(scenario.scenario=="Base")].groupby("policy").sum(numeric_only=True)
saved_exposure=b.shortage_exposure_pkr-p.shortage_exposure_pkr
extra_excl=(p.relevant_cost_pkr-p.shortage_exposure_pkr)-(b.relevant_cost_pkr-b.shortage_exposure_pkr)
break_even=max(0,extra_excl/saved_exposure) if saved_exposure>0 else float("nan")
memo=f"""# Lucky Cement | Replenishment decision
MGT-353 · Portfolio Milestone 2 · Ordinary Portland Cement, 50 kg

**Decision.** {recommended.capitalize()} across a limited set of Karachi/Sindh dealer nodes, with weekly review of exceptions and working capital. Trial the plant component settings in parallel as a material availability check.

| Dealer OPC KPI | Current policy | Proposed policy |
|---|---:|---:|
| Unit fill rate | {b.fill:.2%} | {p.fill:.2%} |
| Stockout series-days | {b.stockout_days:,.0f} | {p.stockout_days:,.0f} |
| Average inventory value | PKR {b.avg_inventory_pkr/1e6:,.2f}m | PKR {p.avg_inventory_pkr/1e6:,.2f}m |
| Inventory turns | {b.turns:.1f}x | {p.turns:.1f}x |
| Days of supply | {b.days:.1f} | {p.days:.1f} |
| Relevant annual cost | PKR {b.relevant_cost_pkr/1e6:,.2f}m | PKR {p.relevant_cost_pkr/1e6:,.2f}m |

The one-year holdout begins 1 October 2025. The baseline reviews inventory every three calendar days. The proposed policy checks it daily, using lead-time demand, safety stock and an EOQ adjusted to lot sizes, minimum orders and capacity. The 95% target is a cycle-service design input. Actual unit fill rate is measured separately.

## What could reverse the decision

Across the specified scenarios, proposed dealer cost changes by PKR {case["Delta cost PKR"].min()/1e6:+.2f}m to {case["Delta cost PKR"].max()/1e6:+.2f}m against the corresponding baseline. At fixed base-case operating quantities, the break-even shortage-penalty multiplier is {break_even:.2f} times the assumed PKR 420 per lost bag. If shortage costs are near zero, compare the direct ordering, holding and write-off costs before approving rollout. If actual lead times and demand surge together, recalibrate safety stock using empirical lead-time demand. Review supplier disruption separately from the average service target.

## Pilot and controls

The inventory manager should check daily reorder alerts and quarantine moisture-damaged returns. The COO should review delayed receipts, plant materials at risk and exceptions by location. The CEO should monitor service gains alongside stock value and ordering cost. Compare the first four weeks with a matched control group and recalibrate before expanding.

Plant input results are conditional on the historical dealer production plan. The model flags material shortfalls. It does not simulate constrained kiln output, distributor routing or the feedback from plant shortages into dealer receipts. Confirm supplier receipt history, dealer demand, inventory write-offs, warehouse capacity and the contribution loss per unfilled bag before deploying.

{disclosure}

GitHub submission destination: https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN
"""
(DOCS/"Management_Recommendation.md").write_text(memo)
def memo_pdf():
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from xml.sax.saxutils import escape
    doc=SimpleDocTemplate(str(DOCS/"Management_Recommendation.pdf"),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=43,bottomMargin=43)
    styles=getSampleStyleSheet()
    styles["BodyText"].leading=14
    flows=[]; table=[]
    for line in memo.splitlines():
        if line.startswith("|"):
            if "|---" not in line: table.append([v.strip() for v in line.strip("|").split("|")])
            continue
        if table:
            t=Table(table,colWidths=[211,144,144]); t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor(navy)),("TEXTCOLOR",(0,0),(-1,0),colors.white),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor(fog)]),("BOTTOMPADDING",(0,0),(-1,-1),6)]));flows.append(t);table=[]
        if not line.strip(): flows.append(Spacer(1,5));continue
        if line.startswith("## "): flows.append(Paragraph(escape(line[3:]),styles["Heading2"]))
        elif line.startswith("# "): flows.append(Paragraph(escape(line[2:]),styles["Title"]))
        elif line.startswith("GitHub submission"): flows.append(Paragraph("GitHub submission destination · <link href='https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN'>Lucky Cement portfolio</link>",styles["BodyText"]))
        else: flows.append(Paragraph(escape(line.replace("**","")),styles["BodyText"]))
    doc.build(flows)
memo_pdf()
print(base[["fill","avg_inventory_pkr","relevant_cost_pkr","stockout_days"]]);print(case[["Delta cost PKR","Fill lift pp"]].to_string())
