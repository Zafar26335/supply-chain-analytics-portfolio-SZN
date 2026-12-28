# Lucky Cement | Milestone 2 BOM review
MGT-353 · Inventory Management Analytics · BOM v1.0 approved

**Decision for student review:** Approved to proceed in chat on 29 November 2026. These are the illustrative scope and inputs used in the transaction model. The model follows Milestone 1's Ordinary Portland Cement category and Karachi/Sindh dealer territory. The Lucky Cement-branded OPC 50 kg bag is the selected representative SKU. The Karachi facility is the assumed source for this teaching model.

| Evidence and section | Verified point | Planning use |
|---|---|---|
| [PSX issuer profile](https://dps.psx.com.pk/company/LUCK/) · Business Description | Lucky Cement Limited manufactures and markets cement and is listed as LUCK | Company and ticker |
| [Lucky Cement interim financial statements](https://dps.psx.com.pk/download/document/264455.pdf) · Note 1.1 | Production facilities at Karachi and Pezu | Karachi facility exists. Its allocation to this sample network is an assumption. |
| [IPO Pakistan copyright journal](https://ipo.gov.pk/system/files/170331.pdf) · Application 2017/1681 | Lucky Cement OPC label shows 50 kg net and 20 bags per metric tonne | Pack conversion |
| [US EPA AP-42](https://www.epa.gov/sites/default/files/2020-10/documents/c11s06.pdf) · Section 11.6.1 and Figure 11.6-1 | Generic material preparation, clinker production, finish grinding with calcium sulfate and packaging | Illustrative process, not a company operating specification |
| [Milestone 1 forecasting dataset](https://chatgpt.com/library?file_id=libfile_8810a991c8e08191a0befc87d99bcac3&account_id=personal) · Product and location columns | Ordinary Portland Cement and Karachi/Sindh territory | Scope continuity. Earlier quantities were synthetic. |

## Process and material structure

1. Crush and proportion dry-basis limestone, clay and iron corrective, then grind to raw meal.
2. Preheat, calcine and sinter the meal. Cool the clinker and store it. Track kiln fuel through the routing, independently of the physical BOM.
3. Finish-grind clinker and gypsum into bulk OPC. Bag at 50 kg net, inspect and release to dry FIFO storage. Dispatch to the modeled dealer network.

The bagged product has three direct lines: clinker, gypsum and one empty bag. Clinker is an intermediate with its own limestone, clay and iron corrective lines. The sample recipe uses 47.5 kg clinker and 2.5 kg gypsum retained per bag. Handling recovery is 99.5% at finishing, 99% for empty bags and 99% on dry raw materials. The net dry raw meal input is 1.55 kg/kg clinker. Its mass reduction reflects modeled kiln chemistry, in addition to handling loss.

## Worked example

For 1,000 finished bags (50 tonnes net), gross requirements are 47,738.69 kg clinker, 2,512.56 kg gypsum and 1,010.10 empty bags in expectation. Round to 1,011 pieces before applying any supplier lot rules. The clinker requirement then drives 59,793.92 kg limestone, 13,501.85 kg clay and 1,446.63 kg iron corrective on a dry gross basis. Compute fuel as gross clinker requirement × 0.11 kg coal-equivalent/kg clinker. The input roll-up uses raw materials, gypsum, bags and fuel and excludes the internal clinker transfer value to prevent double counting. Labour, utilities, depreciation, logistics and conversion overhead are outside this partial cost. For a month with 30,000 planned good bags, multiply the per-1,000 requirements by 30 before applying available stock, open supply and order constraints. Compute production from shipments plus target stock change in the transaction model, and use planned production to explode materials.

## Assumptions and review points

1. Confirm the 50 kg OPC bag is suitable as the representative SKU for the prior OPC category.
2. Confirm the Karachi plant is the teaching-model source for the Karachi/Sindh territory.
3. Review the assumed clinker/gypsum mix and paired low/high bounds.
4. Review mineral quantities and the dry-meal basis. Check moisture separately before converting to as-received tonnes.
5. Confirm where finish-grinding and pack handling losses occur and how recoverable dust/rework would be treated.
6. Confirm packaging specifications and whole-piece rounding.
7. Confirm kiln fuel intensity and fuel blend treatment.
8. Confirm process equipment categories and maintenance parts. Their exact configuration is assumed.
9. Review the material unit costs, MOQs and calendar lead-time ranges in the material master.
10. Check sourcing categories, potential substitutes and qualification requirements before stock policies rely on alternates.

All quantities beyond the public pack conversion, commercial parameters and process configuration are teaching assumptions. Internal records needed to validate the model include packer quality and scrap history, raw meal chemistry and moisture, recipe/yield records, historical landed cost and supplier/production receipt history. Freeze v1.0 at student approval and record any version change before rebuilding dependent records.
