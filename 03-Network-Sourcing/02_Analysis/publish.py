"""Export the three decision dashboards, supporting dictionary, and management memo."""
import json, csv, textwrap
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import PercentFormatter
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from xml.sax.saxutils import escape

R=Path(__file__).resolve().parents[1]
def load(name):return pd.read_csv(R/"01_Data"/f"{name}.csv")
def money(x):return f"PKR {x/1e6:,.2f}m"
N=load("nodes").set_index("node")
SUMMARY=load("plan_summary");F=load("plan_flows");U=load("utilisation");Z=load("zone_coverage")
H=load("dashboard_shipments");E=load("dashboard_exceptions");L=load("lanes_and_distances").set_index("lane")
BASE=SUMMARY[SUMMARY.scenario.eq("Base")].set_index("plan")
b,l,p=[BASE.loc[k] for k in ["Baseline","LP","MILP"]]
delta=b.total_pkr-p.total_pkr
stress=SUMMARY.pivot(index="scenario",columns="plan",values="coverage")
cost=SUMMARY.pivot(index="scenario",columns="plan",values="total_pkr")
D=R/"03_Dashboards"; docs=R/"04_Reports"
navy="#12333e"; teal="#007f73"; gray="#637985"; orange="#bf6339"; light="#e9f3f2"
notice="Illustrative model built from public information and synthetic data. Not company internal data."
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.titlecolor":navy,"text.color":navy,"axes.labelcolor":navy})
def frame(title,role,scope,cards):
    fig=plt.figure(figsize=(13.4,7.5),facecolor="white")
    fig.text(.065,.949,role.upper()+"  /  "+scope,fontsize=10,color=gray,weight="bold")
    fig.text(.065,.892,title,fontsize=24,weight="bold")
    for i,(label,value) in enumerate(cards):
        x=.065+.30*i
        fig.text(x,.802,label,fontsize=10,color=gray)
        fig.text(x,.747,value,fontsize=22,color=teal,weight="bold")
    fig.text(.065,.045,notice,fontsize=9,color=gray)
    return fig
def chart(fig,left,bottom,width,height,title):
    a=fig.add_axes([left,bottom,width,height]);a.set_title(title,loc="left",pad=12,weight="bold",fontsize=11)
    a.set_axisbelow(True);a.grid(axis="y",alpha=.16);return a
def conclusion(fig,txt):fig.text(.065,.095,textwrap.fill(txt,139),va="bottom",fontsize=10,weight="bold")
def save(fig,slug,pdf):
    fig.savefig(D/(slug+".png"),dpi=150)
    pdf.savefig(fig);plt.close(fig)
def ranking(ax,series,label,fmt):
    display=series.iloc[::-1]
    ax.barh(display.index,display,color=teal)
    mx=max(1e-7,float(display.max()));ax.set_xlim(0,mx*1.28)
    for i,x in enumerate(display):ax.text(x+mx*.023,i,fmt(x),va="center",fontsize=8)
    ax.set_xlabel(label)
hist=H.groupby("month").sum(numeric_only=True)
hist["on_time_rate"]=hist.on_time/hist.completed
hist["otif_rate"]=hist.otif/hist.completed
exceptions=E[E.exception.isin(["Late","Late + damage"])].groupby("zone")["size"].sum()
zones=exceptions.sort_values(ascending=False).head(5).rename(index=N.name.to_dict())
plan_util=U[(U.scenario=="Base")& (U.plan=="MILP") & U.capacity.gt(0)].copy()
plan_util["label"]=plan_util.node+" · "+plan_util.kind
busy=plan_util.sort_values("utilization",ascending=False).iloc[0]
base_flow=F[(F.scenario=="Base")&(F.plan=="MILP")]
out=SUMMARY[(SUMMARY.scenario=="Karachi outage")&(SUMMARY.plan=="MILP")].iloc[0]
cases=["Fuel +15%","Demand +20%","Karachi outage","Hyderabad DC unavailable","Volume freight discount"]
savings=(cost.Baseline-cost.MILP)/1e6
with PdfPages(D/"Dashboard_Previews.pdf") as pdf:
    fig=frame("Prioritise the zones with the most late deliveries","Distribution Manager","SYNTHETIC CONSIGNMENT HISTORY · OCT 2023 TO SEP 2026",
      [("Consignments",f"{int(H.shipments.sum()):,}"),("Completed on time",f"{H.on_time.sum()/H.completed.sum():.1%}"),("Freight per tonne-km",f"PKR {H.freight.sum()/H.tonne_km.sum():.1f}")])
    a=chart(fig,.075,.25,.47,.395,"When service missed the promise")
    for label,color in [("on_time_rate",teal),("otif_rate",orange)]:
        a.plot(range(len(hist)),hist[label],color=color,lw=2,label={"on_time_rate":"On time","otif_rate":"On time and in full"}[label])
    a.set_xticks(range(0,len(hist),6),hist.index[::6],rotation=22)
    a.yaxis.set_major_formatter(PercentFormatter(1));a.legend(frameon=False)
    a=chart(fig,.68,.25,.275,.395,"Where late consignments concentrate")
    ranking(a,zones,"Late consignments, including late with damage",lambda q:f"{q:,.0f}")
    conclusion(fig,f"Investigate {zones.index[0]} first. Review carrier hand-off and bag damage by lane. Open consignments are excluded from service rates.")
    save(fig,"01_Distribution_Manager",pdf)
    title="Optimised routes cover base demand; capacity still binds" if p.coverage>.999 else "Optimised routes improve allocation; shortages remain"
    fig=frame(title,"COO","REPRESENTATIVE MONTH · PLANNING MODEL",
      [("Base demand coverage",f"{p.coverage:.1%}"),("Capacity pressure",f"{busy.utilization:.0%} utilised"),("Karachi outage coverage",f"{out.coverage:.1%}")])
    a=chart(fig,.075,.24,.45,.42,"Where the recommended plan moves cement")
    coords=N.loc[[*set(base_flow.plant),*set(base_flow.dc.dropna()),*set(base_flow.zone)]]
    connections={}
    for r in base_flow.itertuples():
        chain=[r.plant]+([r.dc] if isinstance(r.dc,str) else [])+[r.zone]
        for q,t in zip(chain,chain[1:]):connections[q,t]=connections.get((q,t),0)+r.tonnes
    # Regional zone extents remain legible if network temporarily pulls from the distant plant.
    for (q,t),v in connections.items():
        a.plot([N.at[q,"lon"],N.at[t,"lon"]],[N.at[q,"lat"],N.at[t,"lat"]],color=teal,alpha=.35,lw=min(5,.5+v/330))
    for kind,color,marker in [("Plant",orange,"^"),("DC",teal,"s"),("Demand zone",navy,"o")]:
        g=coords[coords.kind==kind]
        a.scatter(g.lon,g.lat,color=color,marker=marker,label=kind,s=26,zorder=3)
        for code,r in g.iterrows():
            if kind!="Demand zone":a.annotate(code,(r.lon,r.lat),xytext=(4,5),textcoords="offset points",fontsize=8)
    a.legend(frameon=False,loc="upper left",fontsize=8)
    a.set_xlabel("Longitude (°E) · schematic, lines are not road alignments");a.set_ylabel("Latitude (°N)")
    a=chart(fig,.70,.24,.25,.42,"Which capacity binds first")
    top=plan_util.set_index("label").utilization.sort_values(ascending=False).head(6)
    ranking(a,top,"Share of modeled capacity",lambda q:f"{q:.0%}")
    a.axvline(1,color=orange,ls="--",lw=1)
    a.xaxis.set_major_formatter(PercentFormatter(1))
    conclusion(fig,f"Monitor {busy.node} {busy.kind.lower()} first. Under the modeled Karachi outage, {out.unserved_t:,.0f} tonnes remain uncovered even after re-routing.")
    save(fig,"02_COO",pdf)
    fig=frame(f"Network redesign lowers annualised modeled cost by PKR {12*delta/1e6:,.1f}m","CEO","REPRESENTATIVE MONTH × 12 · BASE CASE",
      [("Recommended DC footprint",p.footprint),("One-time candidate capex",money(p.capex_pkr)),("Base landed cost per tonne",f"PKR {p.landed_pkr_t:,.0f}")])
    a=chart(fig,.155,.245,.335,.41,"How much value comes from changing the footprint")
    values=pd.Series({"Existing-style dispatch":b.total_pkr/1e6,"Allocation LP":l.total_pkr/1e6,"Location MILP":p.total_pkr/1e6})
    cuts=(values.iloc[0]-values).iloc[1:]
    ranking(a,cuts,"Monthly relevant cost saved vs existing style (PKR m)",lambda q:f"{q:.2f}")
    a=chart(fig,.69,.245,.25,.41,"Coverage under the five stress tests")
    series=stress.loc[cases,"MILP"]
    ranking(a,series,"Demand coverage after reoptimisation",lambda q:f"{q:.1%}")
    a.xaxis.set_major_formatter(PercentFormatter(1))
    conclusion(fig,"Pilot allocation first: it captures most of the modeled benefit. Validate site economics and outage coverage before changing leases.")
    save(fig,"03_CEO",pdf)

# The map is also available as a stand-alone evidence exhibit.
fig,ax=plt.subplots(figsize=(10.5,7))
for kind,marker,color in [("Plant","^",orange),("Port","D",gray),("DC","s",teal),("Demand zone","o",navy)]:
    g=N[N.kind==kind]
    ax.scatter(g.lon,g.lat,s=38,marker=marker,color=color,label=kind)
    for ident,r in g.iterrows():ax.annotate(ident,(r.lon,r.lat),xytext=(4,4),textcoords="offset points",fontsize=8)
ax.set(title="Lucky Cement modeled network · site locations and zone centroids",xlabel="Longitude (°E)",ylabel="Latitude (°N)")
ax.legend(frameon=False);ax.grid(alpha=.14);fig.text(.1,.025,notice)
fig.savefig(docs/"Network_Map.png",dpi=150,bbox_inches="tight");plt.close(fig)

dictionary={
"nodes":("node","One node"),"demand_monthly":("month + zone + sku","One month/zone/SKU"),"supply":("plant","One plant"),
"lanes_and_distances":("lane","One directional road leg"),"freight_rates":("lane","One base tariff per leg"),
"dc_costs":("dc","One modeled existing or candidate DC"),"shipments":("shipment_id","One dealer consignment"),
"shipment_legs":("shipment_id + leg_number","One transport leg; do not sum leg tonnes as delivered volume"),
"inventory_params":("zone + sku","One zone level inventory policy rolled up from Milestone 2"),
"constraints":("rule","One modeled constraint"),"scenarios":("scenario","One case with sparse overrides"),
"paths":("path_id","One feasible plant-direct-zone or plant-DC-zone path"),"plan_summary":("scenario + plan","One network solution"),
"plan_flows":("scenario + plan + path_id","One nonzero modeled flow"),"utilisation":("scenario + plan + node + kind","One capacity resource"),
"zone_coverage":("scenario + plan + zone","One zone service outcome"),"dashboard_shipments":("month + zone + lane","One historical fact roll-up"),
"dashboard_exceptions":("month + zone + exception","One historical exception roll-up"),
}
def field(name):
    if name.endswith("_pkr_t"):return "PKR per metric tonne"
    if name.endswith("_pkr"):return "Pakistani rupees"
    if name.endswith("_t") or name=="tonnes":return "Metric tonnes"
    if name.endswith("_h") or name=="hours":return "Hours"
    if name in {"coverage","utilization","ot_if","holding_annual","annual_holding_rate"}:return "Decimal fraction"
    return {"road_km":"Estimated road kilometres","otif":"Completed consignment count or flag for on-time and damage-free delivery",
     "delivered":"Delivery timestamp; blank when open at observation cut-off","lane":"Directional leg code; final leg on shipment header",
     "stock_factor":"Modeled DC tonne of stock per monthly routed tonne","tonne_km":"Leg tonnes multiplied by road km, summed over legs",
     "provenance":"Evidence classification","damage_bags":"Damaged bags at delivery, blank when open",
     "status":"Operational status or optimisation status","capex_months":"Straight-line economic allocation horizon in months"}.get(name,name.replace("_"," ").capitalize())
with (docs/"data_dictionary.csv").open("w",newline="") as file:
    writer=csv.writer(file)
    writer.writerow(["table","key","grain","field","inferred_csv_type","definition_or_unit"])
    for name,(key,grain) in dictionary.items():
        for col,dtype in load(name).dtypes.items():writer.writerow([name,key,grain,col,dtype,field(col)])

sources={"summary":SUMMARY,"flow":F,"util":U,"zone":Z,"ship":H,"exceptions":E,"nodes":N.reset_index()}
packed={k:json.loads(v.to_json(orient="records",double_precision=7)) for k,v in sources.items()}
(D/"Distribution_Dashboards.html").write_text((R/"02_Analysis/dashboard_template.html").read_text().replace("__FACTS__",json.dumps(packed,separators=(",",":"))))
base_footprint=p.footprint
first_lines=[
 f"Pilot the {base_footprint} footprint and reallocate routes only after carrier quotes and site terms validate the modeled benefit. The allocation-only LP is the lower-commitment first step.",
 f"The base MILP covers {p.coverage:.1%} of representative monthly demand ({p.demand_t:,.0f} t). It reduces decision cost by {money(delta)} per month or {money(12*delta)} annualised. Production, freight, handling, holding, site fixed costs, capex equivalent and assumed shortage penalties are included in decision cost.",
 f"Fleet and site limits narrow the cheapest feasible choices. {busy.node} {busy.kind.lower()} reaches {busy.utilization:.0%} in the base plan. The Karachi outage leaves {out.unserved_t:,.0f} t uncovered after reoptimisation, so validate contingency supply before withdrawing capacity.",
 f"The existing-footprint LP captures {money(b.total_pkr-l.total_pkr)} monthly savings without opening a candidate location. The MILP improves further by {money(l.total_pkr-p.total_pkr)} per month. For the chosen routes, a recurring redesign-only cost above that incremental margin would make the existing-footprint plan cheaper, all else equal. Any new leases, closure fees and provider commitments need actual quotes.",
 "Gather order-level volumes, verified road times and contracted tariffs, payload and dispatch calendars, DC leases and exit costs, dry-storage limits, real contribution loss for missed orders and validated clinker availability. Use the pilot to check actual landed cost, delivery compliance and volume mix before committing.",
]
repo="https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN"
summary_dict=dict(shipments=int(H.shipments.sum()),monthly_t=float(p.demand_t),baseline=float(b.total_pkr),lp=float(l.total_pkr),milp=float(p.total_pkr),annual_gain=float(12*delta),footprint=p.footprint,base_coverage=float(p.coverage),outage_coverage=float(out.coverage),bottleneck=busy.node,capex=float(p.capex_pkr),open=int(H.shipments.sum()-H.completed.sum()))
(docs/"headline_results.json").write_text(json.dumps(summary_dict,indent=2))
styles=getSampleStyleSheet()
styles["BodyText"].leading=14
doc=SimpleDocTemplate(str(docs/"Management_Recommendation.pdf"),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=45,bottomMargin=44)
story=[Paragraph("Lucky Cement | Distribution decision",styles["Title"]),Paragraph("Portfolio Milestone 3 · Supply Chain Analytics · Ordinary Portland Cement, 50 kg",styles["BodyText"]),Spacer(1,12)]
table=[["Representative month","Existing style","Allocation LP","Location MILP"],
       ["Demand coverage",*[f"{x.coverage:.1%}" for x in [b,l,p]]],
       ["Decision cost",*[money(x.total_pkr) for x in [b,l,p]]],
       ["DC footprint",*[x.footprint for x in [b,l,p]]],
       ["Candidate capex",*[money(x.capex_pkr) for x in [b,l,p]]]]
t=Table(table,colWidths=[142,119,119,119]);t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor(navy)),("TEXTCOLOR",(0,0),(-1,0),colors.white),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor(light)]),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
story+=[t,Spacer(1,12)]
for title,paragraph in zip(["Decision","Economics","Continuity of supply","When the decision changes","Before committing"],first_lines):
    story.extend([Paragraph(title,styles["Heading3"]),Paragraph(escape(paragraph),styles["BodyText"])])
story += [Spacer(1,12),Paragraph(escape(notice),styles["BodyText"]),Paragraph(f"GitHub submission destination · <link href='{repo}'>Lucky Cement portfolio</link>",styles["BodyText"])]
doc.build(story)
