# Lucky Cement | Procurement and Sourcing Management Analytics
Syed Zafar Naveed · MGT-353 · Portfolio Milestone 4 · OPC 50 kg · Karachi

**Decision.** Pilot a qualified second fuel source for 30% of the largest modeled supplier's allocation and introduce pre-payment quantity and discount verification. The 36-month base model reduces decision cost by PKR 9.03m. This depends on alternate service, price and the actual cost of a late or rejected order.

| Open | Purpose |
|---|---|
| [Management recommendation](docs/Management_Recommendation.pdf) | Decision economics, risk, break-even and validation before deployment |
| [Excel workbook](workbook/Lucky_Cement_M4_Procurement.xlsx) | 10,000-line purchasing audit, monthly spend, supplier scorecards, NCRs, exceptions and scenario reconciliation |
| [Open dashboard](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/04-Procurement/dashboards/Procurement_Dashboards.html) · [PDF previews](dashboards/Dashboard_Previews.pdf) | Filter by role, item, year and scenario |
| [BOM and approval](00_BOM/Review.md) · [Assumptions](docs/Evidence_and_Assumptions.md) | Product scope, earlier approval and information provenance |
| [KPI and relationship guide](docs/KPIs_and_Model.md) · [Field dictionary](docs/data_dictionary.csv) | Grain, definitions, exclusions and scenario design |
| [Validation](docs/validation.csv) · [Independent checks](docs/Independent_Checks.md) · [AI log](docs/AI_Use_Log.md) | Executed controls and reconciliation |
| [Power Query guide](workbook/Refresh.md) | Parameter, joins, one-row-per-PO output and Windows refresh helper |

[Submission checklist](SUBMISSION_CHECKLIST.md)

## Dashboard previews

### Procurement Manager
![Procurement Manager](dashboards/Procurement_Manager.png)

### COO
![COO](dashboards/COO.png)

### CEO
![CEO](dashboards/CEO.png)

## Reproduce
Install requirements.txt, then run `python src/model.py`, `python src/category_review.py` and `python src/report.py`. To rebuild the supplied workbook in the Codex authoring runtime, generate a temporary JSON file with `python src/excel_input.py`, call build_excel.mjs with the project directory and JSON file as arguments using the artifact-tool runtime, and run `python src/embed_power_query.py`. Run `python src/package.py` for the ZIP. Source data, outputs and reports are included for immediate use.

[GitHub submission destination](https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN). The archive contains a dedicated 04-Procurement folder.

Illustrative model built from public information and synthetic data. Not company internal data.
