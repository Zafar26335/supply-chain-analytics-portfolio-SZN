# Lucky Cement | Inventory Management Analytics
**MGT-353 · Portfolio Milestone 2 · Ordinary Portland Cement, 50 kg · Karachi/Sindh**

A three-year synthetic inventory model covering 24 OPC stocking points and 8 plant input and spare series. On the 12-month dealer holdout, the daily reorder-point policy raises fill from **92.02% to 99.74%** and reduces modeled relevant cost from **PKR 70.58m to PKR 16.32m**, while average stock value rises from **PKR 20.71m to PKR 40.43m**. Pilot under a working-capital cap and verify the lost-sales penalty before scaling.

| Open | Contents |
|---|---|
| [Management recommendation](04_Reports/Management_Recommendation.pdf) | Decision, cost and working-capital trade-off, sensitivity |
| [Open dashboard](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/02-Inventory/03_Dashboards/Inventory_Dashboards.html) | Filter by role, region, item and scenario |
| [Excel analysis](02_Analysis/Lucky_Cement_M2_Inventory.xlsx) | Formulas, policy reconciliation, scenarios, imported report tables |
| [Approved BOM workbook](00_BOM/Lucky_Cement_BOM_v1.0.xlsx) | Version 1.0, explosion for 1,000 bags, routing, equipment and sourcing |
| [Evidence and assumptions](00_BOM/Review.md) | Public evidence, process and input boundaries |
| [Methods and KPI catalogue](04_Reports/Methods_and_KPIs.md) | Policy, scenarios, relationships, limits and metric definitions |
| [Validation checks](04_Reports/validation_checks.csv) and [independent recomputation](04_Reports/Independent_Checks.md) | Data integrity and three raw-data formula checks |
| [Data dictionary](04_Reports/data_dictionary.csv) and [AI log](04_Reports/AI_Use_Log.md) | Field definitions, AI use and verification |
| [Power Query](02_Analysis/Power_Query_Guide.md) | M source and refresh steps |

## Dashboards

### Inventory Manager
Which depots need an order, and which need a receipt confirmed?

![Inventory manager dashboard](03_Dashboards/01_Inventory_Manager.png)

### COO
How much do stockouts fall, and where do they persist?

![Operations dashboard](03_Dashboards/02_COO.png)

### CEO
How much cash does better service tie up, and what would reverse the cost advantage?

![Executive dashboard](03_Dashboards/03_CEO.png)

[Download all dashboard previews as a PDF](03_Dashboards/Dashboard_Previews.pdf).

## Reproduce

From the Milestone 2 folder, install `requirements.txt`, then run `python 02_Analysis/run.py`, `python 02_Analysis/independent_checks.py`, and `python 02_Analysis/publish.py`. The workbook building source is included and uses the separate Codex spreadsheet authoring runtime. The Excel files are supplied ready to open. Dashboard HTML is self-contained and works offline. The analysis workbook includes recalculating formula checks. The workbook contains embedded Power Query definitions. Set the data folder and refresh in desktop Excel. A Windows Excel loading script is included.

Portfolio repository: [supply-chain-analytics-portfolio-SZN](https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN). This folder is structured for `02-Inventory`.

Illustrative model built from public information and synthetic data. Not company internal data.
