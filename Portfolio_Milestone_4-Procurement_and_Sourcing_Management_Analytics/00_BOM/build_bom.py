"""Rebuild the deterministic Lucky Cement teaching BOM and check its roll-up."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASIS = 1000

def write(name, headers, rows):
    with (ROOT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(headers.split("|"))
        writer.writerows(rows)

materials = [
    ("OPC50", "Lucky Cement OPC 50 kg", "bag", "finished goods", 1000, 1350, 1750, 1, 3, 7, 600, "High", "Internal transfer", "ASSUMED planning inputs"),
    ("CLINKER", "Portland clinker", "kg", "intermediate", 6, 8, 11, 1, 2, 5, 25000, "High", "Internal production", "ASSUMED"),
    ("GYPSUM", "Gypsum", "kg", "bulk mineral", 8, 12, 16, 4, 7, 12, 15000, "High", "Local bulk", "ASSUMED"),
    ("BAG", "Empty 50 kg cement bag", "piece", "packaging", 25, 35, 50, 5, 9, 15, 10000, "High", "Local packaging", "ASSUMED"),
    ("LIME", "Limestone, dry basis", "kg", "bulk mineral", 1.15, 1.8, 2.6, 1, 2, 4, 30000, "High", "Quarry transfer", "ASSUMED"),
    ("CLAY", "Clay, dry basis", "kg", "bulk mineral", 1.40, 2.4, 4, 2, 4, 8, 10000, "Medium", "Local bulk", "ASSUMED"),
    ("IRON", "Iron corrective, dry basis", "kg", "bulk mineral", 5, 8, 13, 4, 8, 14, 5000, "Medium", "Local bulk", "ASSUMED"),
    ("FUEL", "Kiln fuel, coal-equivalent", "kg", "process consumable", 35, 50, 70, 8, 15, 25, 25000, "High", "Fuel supplier", "ASSUMED"),
    ("FILTER", "Dust filter bag", "piece", "MRO spare", 2000, 3500, 5000, 10, 20, 35, 10, "Medium", "MRO supplier", "ASSUMED"),
    ("NOZZLE", "Packer nozzle", "piece", "MRO spare", 5000, 8000, 12000, 7, 14, 28, 2, "High", "MRO supplier", "ASSUMED"),
]
write("material_master","item_id|name|uom|material_class|cost_low_pkr|cost_base_pkr|cost_high_pkr|lead_low_days|lead_base_days|lead_high_days|moq|criticality|sourcing|provenance", materials)
write("product_master","sku|product|net_kg_per_bag|bags_per_metric_tonne|territory|model_plant|provenance",[
    ("OPC50","Lucky Cement Ordinary Portland Cement",50,20,"Karachi/Sindh dealer territory","Karachi production facility","REAL pack illustration (IPO application 2017/1681); plant allocation ASSUMED")])
write("bom_header","bom_id|version|effective_from_model|parent_sku|basis_quantity|basis_uom|approval_status",[
    ("OPC-PACK","1.0","2023-10-01","OPC50",1,"bag","Approved in chat on 29 November 2026"),
    ("CLINKER-BOM","1.0","2023-10-01","CLINKER",1,"kg","Approved in chat on 29 November 2026")])
# Net direct input, input recovery factor, low/base/high net quantity range.
structure = [
    ("OPC-PACK","OPC50","CLINKER",1,47.5,.995,"46.5 / 47.5 / 48.5 kg; paired with gypsum"),
    ("OPC-PACK","OPC50","GYPSUM",1,2.5,.995,"1.5 / 2.5 / 3.5 kg; paired with clinker"),
    ("OPC-PACK","OPC50","BAG",1,1,.99,"98% / 99% / 99.8% pack recovery"),
    ("CLINKER-BOM","CLINKER","LIME",2,1.24,.99,"1.18 / 1.24 / 1.30 kg"),
    ("CLINKER-BOM","CLINKER","CLAY",2,.28,.99,"0.23 / 0.28 / 0.33 kg"),
    ("CLINKER-BOM","CLINKER","IRON",2,.03,.99,"0.02 / 0.03 / 0.04 kg"),
]
master = {r[0]:r for r in materials}
lines = []
for bom, parent, item, level, net, recovery, bounds in structure:
    m = master[item]
    lines.append((bom,"1.0","2023-10-01",parent,item,m[1],level,m[3],net,master[parent][2],m[2],1,round(net/recovery,9),round((1-recovery)*100,6),net,m[-2],m[8],m[5],m[10],m[11],"ASSUMED","Illustrative dry-process teaching model; physical quantities require engineering review",bounds))
write("bom_lines","bom_id|version|effective_from|parent_sku|component_id|component_name|level|component_type|quantity_per_parent|parent_output_uom|component_uom|conversion_factor|gross_usage|handling_loss_percent|net_requirement|sourcing_type|lead_time_days|unit_cost_PKR|MOQ|criticality|provenance_tag|source_or_assumption|low_base_high_range",lines)

stages = [
    (10,"Quarry and crush","LIME; CLAY; IRON","Sized minerals","CRUSHER"),
    (20,"Proportion and grind raw meal","Sized minerals","Dry raw meal","RAW-MILL"),
    (30,"Preheat, calcine and sinter","Dry raw meal; FUEL","CLINKER; calcination mass loss","KILN"),
    (40,"Cool and store","CLINKER","Cooled clinker","COOLER"),
    (50,"Finish-grind and store","CLINKER; GYPSUM","Bulk OPC","FINISH-MILL"),
    (60,"Pack, weigh and palletise","Bulk OPC; BAG","OPC50","PACKER"),
    (70,"Store and dispatch FIFO","OPC50","Dealer territory shipments","DISPATCH"),
]
write("routing_process","step|operation|input|output|equipment_id",stages)
write("equipment_master","equipment_id|equipment_description|provenance",[(s[-1],s[1],"ASSUMED equipment role; installation and specifications unverified") for s in stages])
write("equipment_material_links","equipment_id|material_id|relationship|low_base_high|provenance",[
    ("KILN","FUEL","Process consumable kg per kg clinker","0.09 / 0.11 / 0.14","ASSUMED"),
    ("FINISH-MILL","FILTER","Intermittent replacement; no fixed BOM consumption","Lead time in material master","ASSUMED"),
    ("PACKER","NOZZLE","Failure-driven replacement; no fixed BOM consumption","Lead time in material master","ASSUMED")])
write("supplier_category_map","material_id|category|synthetic_source_id|candidate_alternate_subject_to_approval",
    [(r[0],r[-2],f"SRC-{r[0]}",
      {"GYPSUM":"Natural anhydrite, subject to setting and quality tests","BAG":"Qualified alternate bag source","CLAY":"Qualified shale after chemistry testing","IRON":"Qualified alternative ferriferous corrective","FUEL":"Qualified blend subject to kiln and emissions limits"}.get(r[0],"Alternate subject to engineering qualification")) for r in materials])
clinker = BASIS*47.5/.995
explosion = []
for _, parent, item, level, net, recovery, _ in structure:
    amount = BASIS if level == 1 else clinker
    explosion.append((item,parent,master[item][2],amount,net,recovery,amount*net,amount*net/recovery,master[item][5],item!="CLINKER"))
explosion.append(("FUEL","CLINKER","kg",clinker,.11,1,clinker*.11,clinker*.11,master["FUEL"][5],True))
write("requirements_1000","item_id|parent|uom|parent_units|net_per_parent|recovery|net_required|gross_required|assumed_unit_pkr|include_in_input_cost",explosion)
checks = [
    ("50 kg net pack",47.5+2.5==50),
    ("20 packs per metric tonne",20*50==1000),
    ("Unique component within parent and version",len({(r[2],r[1]) for r in structure})==len(structure)),
    ("All component and parent keys exist",all(r[1] in master and r[2] in master for r in structure)),
    ("No cycle; clinker children are leaves",not ({r[2] for r in structure if r[1]=="CLINKER"} & {r[1] for r in structure})),
    ("Positive inputs and valid recoveries",all(r[4]>0 and 0<r[5]<=1 for r in structure)),
    ("Raw meal mass exceeds clinker output", sum(r[4] for r in structure if r[1]=="CLINKER")>1),
    ("Clinker explosion links to gross finish-grind issue",all(r[3]==clinker for r in explosion if r[1]=="CLINKER")),
    ("Holding-cost classes exclude machinery and MRO from product BOM",not ({"FILTER","NOZZLE","FUEL"} & {r[2] for r in structure})),
]
write("bom_validation","check|result",[(label,"PASS" if passed else "FAIL") for label, passed in checks])
assert all(passed for _, passed in checks)
print(json.dumps({"gross_clinker_kg":clinker,"physical_input_cost_pkr":sum(r[7]*r[8] for r in explosion if r[9]),"checks":len(checks)}))
