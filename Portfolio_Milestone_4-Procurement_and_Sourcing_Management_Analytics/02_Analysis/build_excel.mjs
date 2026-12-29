import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const root=process.argv[2],tables=JSON.parse(await fs.readFile(process.argv[3],'utf8')),wb=Workbook.create();
function grid(name,rows){
 const sh=wb.worksheets.add(name);
 for(let r=0;r<rows.length;r+=1500){const group=rows.slice(r,r+1500);sh.getRangeByIndexes(r,0,group.length,rows[0].length).values=group;}
 const h=sh.getRangeByIndexes(0,0,1,rows[0].length);h.format.fill='#12333e';h.format.font.color='#ffffff';h.format.font.bold=true;
 for(let c=0;c<rows[0].length;c++)sh.getRangeByIndexes(0,c,rows.length,1).format.columnWidth=Math.min(48,Math.max(15,2+Math.max(...rows.slice(0,60).map(r=>String(r[c]??'').length))));
 return sh;
}
const intro=grid('Decision Summary',[['Lucky Cement | Procurement','36-month cohort through September 2026'],['Committed · PKR',0],['Net invoiced after credits · PKR',0],['Paid including tax · PKR',0],['Overdue including tax · PKR',0],['OTIF on due PO lines',0],['Residual leakage · PKR',0],['Disclosure','Illustrative model built from public information and synthetic data. Not company internal data.']]);
intro.getRange('A:A').format.columnWidth=42;intro.getRange('B:B').format.columnWidth=92;
for(const [name,rows] of Object.entries(tables))grid(name,rows);
intro.getRange('B2:B7').formulas=[['=SUM(Monthly!B2:B37)'],['=SUM(Monthly!C2:C37)-SUM(Monthly!D2:D37)'],['=SUM(Monthly!E2:E37)'],['=SUM(Monthly!F2:F37)'],['=SUM(Monthly!I2:I37)/SUM(Monthly!H2:H37)'],['=SUM(Monthly!G2:G37)']];
intro.getRange('B2:B7').setNumberFormat('#,##0.00');intro.getRange('B6').setNumberFormat('0.00%');
const sh=wb.worksheets.getItem('Scenarios');sh.getRange('L1:M1').values=[['Excel total cost','Difference vs Python']];
for(let i=2;i<=13;i++)sh.getRange('L'+i+':M'+i).formulas=[[`=SUM(E${i}:H${i})`,`=L${i}-I${i}`]];
wb.recalculate();
if(sh.getRange('M2:M13').values.flat().some(x=>typeof x!=='number'||Math.abs(x)>.01))throw Error('Scenario mismatch');
const check=tables['PO Line Audit'].slice(1).reduce((s,r)=>s+r[6],0);if(Math.abs(check-intro.getRange('B2').values[0][0])>.02)throw Error('PO totals mismatch');
await(await SpreadsheetFile.exportXlsx(wb)).save(root+'/02_Analysis/Lucky_Cement_M4_Procurement.xlsx');
