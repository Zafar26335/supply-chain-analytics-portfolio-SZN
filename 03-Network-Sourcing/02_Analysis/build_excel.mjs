import fs from "node:fs/promises";
import {Workbook,SpreadsheetFile} from "@oai/artifact-tool";
const out=process.argv[2], t=JSON.parse(await fs.readFile(process.argv[3],"utf8"));
const wb=Workbook.create();
function grid(sh,rows){
 sh.getRangeByIndexes(0,0,rows.length,rows[0].length).values=rows;
 const head=sh.getRangeByIndexes(0,0,1,rows[0].length);head.format.fill="#12333e";head.format.font.color="#ffffff";head.format.font.bold=true;
 for(let i=0;i<rows[0].length;i++){
  sh.getRangeByIndexes(0,i,rows.length,1).format.columnWidth=Math.max(15,Math.min(44,2+Math.max(...rows.slice(0,100).map(r=>String(r[i]??"").length))));
 }
}
const cover=wb.worksheets.add("Read Me"), report=wb.worksheets.add("Decision Summary"), solver=wb.worksheets.add("Solver Example");
grid(cover,[["LUCKY CEMENT","Distribution network optimisation · Milestone 3"],["Scope","OPC 50 kg · 12 Karachi/Sindh demand zones · 36 synthetic months"],["Disclosure","Illustrative model built from public information and synthetic data. Not company internal data."],["Models","Existing-style dispatch rule, allocation LP, location-allocation MILP."],["Dashboard","See offline HTML dashboard for filters and dashboard previews for visuals."],["Power Query","DistributionFact.pq loads the shipment fact. See workbook guide for refresh and audits."],["Cost verification","Decision Summary recomputes each scenario/plan cost and coverage from numeric columns."],["Solver","Small auditable demonstration in Solver Example. Main models run in Python PuLP/CBC."]]);
cover.getRange("B:B").format.columnWidth=98;cover.getRange("A1:B8").format.wrapText=true;cover.getRange("A1:B8").format.rowHeight=32;
for(const [name,rows] of Object.entries(t))grid(wb.worksheets.add(name),rows);
const audit=wb.worksheets.getItem("Join Audit");
audit.getRange("D1").values=[["Join delta"]];
for(let r=2;r<=6;r++)audit.getRange("D"+r).formulas=[[`=C${r}-B${r}`]];
const h=t.Plans[0], addr=k=>{
 let n=h.indexOf(k)+1,r="";
 while(n){n--;r=String.fromCharCode(65+n%26)+r;n=Math.floor(n/26);}
 return r;
};
const rows=t.Plans.slice(1).map(x=>[x[0],x[1],x[2],0,0,0,0,0,0,x[h.indexOf("footprint")]]);
grid(report,[["Scenario","Plan","Status","Demand t","Excel coverage","Excel landed PKR/t","Excel decision PKR","Cost difference","Coverage difference","DC footprint"],...rows]);
const cols=["production_pkr","freight_pkr","handling_pkr","dc_holding_pkr","fixed_pkr","monthly_capex_pkr","dealer_holding_pkr","shortage_pkr"];
for(let r=2;r<=t.Plans.length;r++){
 const ref=k=>`Plans!${addr(k)}${r}`, landed=cols.slice(0,-1).map(ref).join("+");
 report.getRange("D"+r+":I"+r).formulas=[[`=${ref("demand_t")}`,`=${ref("served_t")}/D${r}`,`=(${landed})/${ref("served_t")}`,`=${landed}+${ref("shortage_pkr")}`,`=G${r}-${ref("total_pkr")}`,`=E${r}-${ref("coverage")}`]];
}
report.getRange("D2:I"+t.Plans.length).setNumberFormat("#,##0.00");report.getRange("E2:E"+t.Plans.length).setNumberFormat("0.00%");
grid(solver,[["Lane","Unit cost PKR/t","Flow t"],["A to X",10,80],["A to Y",20,20],["B to X",18,0],["B to Y",12,50],["Total cost",0,0],[""],["Constraint","Calculated","Capacity or demand"],["Plant A",0,100],["Plant B",0,50],["Zone X",0,80],["Zone Y",0,70]].map(r=>[r[0]??"",r[1]??null,r[2]??null]));
solver.getRange("C6").formulas=[["=SUMPRODUCT(B2:B5,C2:C5)"]];
solver.getRange("B9:B12").formulas=[["=C2+C3"],["=C4+C5"],["=C2+C4"],["=C3+C5"]];
wb.recalculate();
if(solver.getRange("C6").values[0][0]!==1800)throw Error("Small case mismatch");
if(report.getRange("H2:I"+t.Plans.length).values.flat().some(x=>typeof x!=="number"||Math.abs(x)>.001))throw Error("Reconciliation failed.");
if(audit.getRange("D2:D6").values.flat().some(x=>x!==0))throw Error("Join delta nonzero");
await(await SpreadsheetFile.exportXlsx(wb)).save(out+"/02_Analysis/Lucky_Cement_M3_Distribution.xlsx");
console.log("Excel formulas reconcile all scenario plans and the worked Solver example.");
