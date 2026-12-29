# Lucky Cement | Procurement and Sourcing Management Analytics
Syed Zafar Naveed · MGT-353 · Portfolio Milestone 4 · OPC 50 kg · Karachi

**Decision.** Pilot a qualified second fuel source for 30% of the largest modeled supplier's allocation and introduce pre-payment quantity and discount verification. The 36-month base model reduces decision cost by PKR 9.03m. This depends on alternate service, price and the actual cost of a late or rejected order.

| Open | Purpose |
|---|---|
| [Management recommendation](04_Reports/Management_Recommendation.pdf) | Decision economics, risk, break-even and validation before deployment |
| [Excel workbook](02_Analysis/Lucky_Cement_M4_Procurement.xlsx) | 10,000-line purchasing audit, monthly spend, supplier scorecards, NCRs, exceptions and scenario reconciliation |
| [Open dashboard](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/Portfolio_Milestone_4-Procurement_and_Sourcing_Management_Analytics/03_Dashboards/Procurement_Dashboards.html) · [PDF previews](03_Dashboards/Dashboard_Previews.pdf) | Filter by role, item, year and scenario |
| [BOM and approval](00_BOM/Review.md) · [Assumptions](04_Reports/Evidence_and_Assumptions.md) | Product scope, earlier approval and information provenance |
| [KPI and relationship guide](04_Reports/KPIs_and_Model.md) · [Field dictionary](04_Reports/data_dictionary.csv) | Grain, definitions, exclusions and scenario design |
| [Validation](04_Reports/validation.csv) · [Independent checks](04_Reports/Independent_Checks.md) · [AI log](04_Reports/AI_Use_Log.md) | Executed controls and reconciliation |
| [Power Query guide](02_Analysis/Refresh.md) | Parameter, joins, one-row-per-PO output and Windows refresh helper |

[Submission checklist](SUBMISSION_CHECKLIST.md)

## Dashboard previews

### Procurement Manager
![Procurement Manager](03_Dashboards/Procurement_Manager.png)

### COO
![COO](03_Dashboards/COO.png)

### CEO
![CEO](03_Dashboards/CEO.png)

## Reproduce
Install requirements.txt, then run `python 02_Analysis/model.py`, `python 02_Analysis/category_review.py` and `python 02_Analysis/report.py`. To rebuild the supplied workbook in the Codex authoring runtime, generate a temporary JSON file with `python 02_Analysis/excel_input.py`, call build_excel.mjs with the project directory and JSON file as arguments using the artifact-tool runtime, and run `python 02_Analysis/embed_power_query.py`. Run `python 02_Analysis/package.py` for the ZIP. Source data, outputs and reports are included for immediate use.

[GitHub submission destination](https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN). The archive contains a dedicated Portfolio_Milestone_4-Procurement_and_Sourcing_Management_Analytics folder.

Illustrative model built from public information and synthetic data. Not company internal data.
