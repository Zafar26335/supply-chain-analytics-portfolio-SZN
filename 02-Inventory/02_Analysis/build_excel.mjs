import fs from "node:fs/promises";
import {Workbook,SpreadsheetFile} from "@oai/artifact-tool";
const out=process.argv[2];
const tables=JSON.parse(await fs.readFile(process.argv[3],"utf8"));
const main=Workbook.create(), bom=Workbook.create();
const intro=main.worksheets.add("Read Me"), check=main.worksheets.add("Dashboard Summary");
const bi=bom.worksheets.add("Approval");
const color="#123D49";
function style(range){range.format.fill=color;range.format.font.color="#FFFFFF";range.format.font.bold=true;}
function grid(sh,rows){
 const r=sh.getRangeByIndexes(0,0,rows.length,rows[0].length);
 r.values=rows;
 const hd=sh.getRangeByIndexes(0,0,1,rows[0].length);style(hd);
 for(let j=0;j<rows[0].length;j++){
  const strings=rows.slice(0,150).map(row=>String(row[j]??"").length);
  const c=sh.getRangeByIndexes(0,j,rows.length,1);
  c.format.columnWidth=Math.max(13,Math.min(49,2+Math.max(...strings)));
 }
}
grid(intro,[["Lucky Cement | Milestone 2","Inventory Management Analytics"],["Disclosure","Illustrative model built from public information and synthetic data. Not company internal data."],["Period","October 2023 to September 2026"],["Policy training","October 2023 to September 2025"],["Policy evaluation","October 2025 to September 2026"],["Power Query","See 02_Analysis/Power_Query_Guide.md and InventoryFact.pq. This workbook contains precomputed imports."],["Dashboards","Open 03_Dashboards/Inventory_Dashboards.html for role, region, item and scenario filters."],["Excel vs Python","Policy Build contains auditable Excel formulas and direct differences from Python."],["Raw transactions","Complete CSVs are in the data folder. Demand and receipt samples are included here."],["Units and dates","Physical quantities use each item's UOM. Do not sum bags, pieces and kg. PKR can be aggregated with scope noted."]]);
intro.getRange("B:B").format.columnWidth=100;intro.getRange("A1:B10").format.wrapText=true;intro.getRange("A1:B10").format.rowHeight=31;
grid(bi,[["Lucky Cement | Approved BOM","v1.0"],["Approval","Approved in chat on 29 November 2026"],["Model basis","1 good 50 kg bag. The example models 1,000 bags."],["Disclosure","Illustrative model built from public information and synthetic data. Not company internal data."],["Scope","Karachi supply assumption and Karachi/Sindh dealer territory."]]);
bi.getRange("B:B").format.columnWidth=101;
for(const [name,rows] of Object.entries(tables)){
 const isBOM=name.startsWith("BOM ");
 const sh=(isBOM?bom:main).worksheets.add(name);
 grid(sh,rows);
}
const s=main.worksheets.getItem("Policy Build");
const run=tables["Policy Build"].length;
const headers=["Excel DLT","Excel SD DLT","Excel safety stock","Excel raw ROP","Excel EOQ","Excel adjusted lot","Excel constrained ROP","SS delta","Raw ROP delta","EOQ delta","Lot delta","ROP delta"];
s.getRangeByIndexes(0,21,1,headers.length).values=[headers];style(s.getRange("V1:AG1"));s.getRange("V:AG").format.columnWidth=19;
for(let r=2;r<=run;r++){
 s.getRange("V"+r+":AG"+r).formulas=[[
  `=B${r}*D${r}`,`=SQRT(D${r}*C${r}^2+B${r}^2*E${r}^2)`,`=G${r}*W${r}`,
  `=IF(LEFT(R${r},9)="Empirical",S${r},V${r}+X${r})`,
  `=SQRT(2*B${r}*365*K${r}/(H${r}*(I${r}+J${r})))`,
  `=MIN(N${r},MAX(ROUNDUP(L${r}/M${r},0)*M${r},ROUNDUP(Z${r}/M${r},0)*M${r}))`,
  `=MIN(N${r}-L${r},MAX(0,ROUNDUP(Y${r},0)))`,
  `=X${r}-U${r}`,`=Y${r}-S${r}`,`=Z${r}-T${r}`,`=AA${r}-P${r}`,`=AB${r}-Q${r}`]];
}
s.getRange("V2:AG"+run).setNumberFormat("#,##0.0000");
const exp=bom.worksheets.getItem("BOM requirements_1000");
exp.getRange("K1").values=[["Partial cost PKR"]];style(exp.getRange("K1"));exp.getRange("K:K").format.columnWidth=20;
for(let i=2;i<=8;i++)exp.getRange("K"+i).formulas=[[i===2?"=0":`=H${i}*I${i}`]];
exp.getRange("K9").formulas=[["=SUM(K2:K8)"]];
exp.getRange("K2:K9").setNumberFormat("#,##0.00");
const headers2=["Base case, dealer OPC","Baseline","Proposed","Proposed − baseline"];
grid(check,[headers2,["Unit fill rate",0,0,0],["Stockout series-days",0,0,0],["Average stock value PKR",0,0,0],["Relevant cost PKR",0,0,0],["Inventory turns",0,0,0],["Days of supply",0,0,0]]);
check.getRange("A:A").format.columnWidth=36;check.getRange("B:D").format.columnWidth=23;
const end=tables.Scenarios.length;
const sum=(column,policy)=>`SUMIFS(Scenarios!${column}2:${column}${end},Scenarios!A2:A${end},"Base",Scenarios!B2:B${end},"${policy}",Scenarios!F2:F${end},"Dealer OPC")`;
for(const [col,policy] of [["B","Baseline"],["C","Proposed"]]){
 const formula=[`=${sum("H",policy)}/${sum("G",policy)}`,`=${sum("J",policy)}`,`=${sum("M",policy)}`,`=${sum("P",policy)}`,`=${sum("N",policy)}/${col}4`,`=365/${col}6`];
 check.getRange(col+"2:"+col+"7").formulas=formula.map(x=>[x]);
}
for(let r=2;r<=7;r++)check.getRange("D"+r).formulas=[[`=C${r}-B${r}`]];
check.getRange("B2:D2").setNumberFormat("0.00%");check.getRange("B3:D7").setNumberFormat("#,##0.00");
main.recalculate();bom.recalculate();
const diffs=s.getRange("AC2:AG"+run).values.flat();
if(diffs.some(v=>typeof v!=="number"||Math.abs(v)>.001)) throw Error("Excel and Python mismatch: "+JSON.stringify(diffs.filter(v=>typeof v!=="number"||Math.abs(v)>.001)));
const result=check.getRange("B2:C2").values[0];
if(result.some(v=>typeof v!=="number"||v<0||v>1))throw Error("Dashboard formula mismatch "+JSON.stringify(result));
await (await SpreadsheetFile.exportXlsx(main)).save(out+"/02_Analysis/Lucky_Cement_M2_Inventory.xlsx");
await (await SpreadsheetFile.exportXlsx(bom)).save(out+"/00_BOM/Lucky_Cement_BOM_v1.0.xlsx");
console.log("Excel formula deltas passed for all "+(run-1)+" item-location policies.",result);
