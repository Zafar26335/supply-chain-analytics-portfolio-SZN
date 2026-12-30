# Lucky Cement | Supply Chain Intelligence
IBA Karachi · BBA Supply Chain Analytics Final Capstone 2026  
Faculty: Faisal Jalal · Demonstration: 21 December 2026, 3:30 PM  
Financial model prepared by Syed Zafar Naveed (26335)

## Objective
A standalone Pakistan cement decision-support prototype to connect demand, inventory, procurement, supplier risk, sourcing, sustainability and financial value. It is an academic project, not an official Lucky Cement product or a validated production system.

## Explore the digital twin

[Open the operations control room](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/05-Capstone/control-room/index.html) · [Explore the digital twin](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/05-Capstone/index.html) · [Management decision brief](docs/decision_brief.md)

![Industrial digital twin preview](preview.png)

## Offline use
1. Download/extract the project folder. Open `index.html` in Chrome, Edge or Firefox (not an email preview). All dashboard data and logic are embedded. Source links need internet only if you choose to open them.
2. Start with the digital twin, then select Executive Control Tower. Select a plant, open the inventory and procurement pages, and use Decision Challenge presets. Use Present for the seven-slide presentation and live drill-downs. CSV export is available in the relevant modules.
3. Keep a local copy for the demonstration. The digital twin and its controls were tested in Chromium using the standalone HTML file.

## Evidence and scope
- FY2022–26 historical workbook data: standalone company finances and combined cement/clinker dispatches. FY26 net revenue, cost of sales, gross profit and dispatches agree with FY26 annual report within rounding. Other workbook data were not independently audited.
- FY2027–31 student financial projections, not management guidance. Original Excel workbook is not altered or included in the repository; the extracted data and exact cell lineage are included. FY27 combined dispatch and production assumptions differ by 30.94 thousand tonnes, so the operational model uses combined sales as an illustrative cement-equivalent driver.
- Public reports: company locations, FY26 dispatch and finance, FY25 renewable energy, Q1 FY27 sales and announced expansion. See `docs/sources.md`.
- Synthetic: 24 material-plant rows, 18 anonymous suppliers, 1,200 closed POs and 120 open POs, quantity coefficients, cost rates, stock levels and risk. A deliberately stressed operational cohort is used for demonstration, not an estimate of company supplier performance. No internal ERP data available.
- Scope: Karachi and Pezu, domestic and export distribution, imported/local sourcing; overseas subsidiaries and non-cement businesses excluded to preserve standalone alignment.

## Structure
```
index.html                     # offline integrated control tower + presentation
models/build.py                # deterministic generation, extraction, training, validation
models/dashboard_template.html # readable source (embedded data injected by build)
models/analytics.ipynb         # runnable reproducibility notebook
models/browser_qa.py            # optional Chromium UI regression test
data/financial.csv             # workbook historical and forecast extracts
 data/financial_lineage.csv    # exact source cell references
 data/materials.csv            # material master, planning and ABC inputs
 data/suppliers.csv            # anonymous supplier master
 data/historical_pos.csv       # simulated completed orders
 data/open_pos.csv             # simulated open orders with baseline predicted risk
 data/test_predictions.csv     # holdout predictions
 data/model_metrics.json       # evaluation, thresholds and coefficients
 data/forecast_backtest.csv    # actual vs one-year naive forecast
 data/network_lanes.csv        # illustrative route assumptions
 data/payload.json             # dashboard source data
 docs/                         # methodology, sources, presentation, QA, requirements matrix
```

## Reproduce analytics
Python 3.10+ with NumPy and scikit-learn: `pip install -r requirements.txt`, then `python models/build.py` from the project folder. This reads the checked-in financial extract, regenerates the synthetic records using seed 26335, fits logistic regression, computes evaluation, and regenerates `index.html`. Optionally supply the original workbook: `python models/build.py "path/to/Zafar - Final Financial Model - 10.12.2026.xlsx"` (extracts saved cached values only). The original workbook is not required for reproduction. The notebook provides a runnable walkthrough. A different package version may cause minor numerical changes.

## Findings and decisions (simulation, not actual operational results)
At baseline the model ranks 68 of 120 open POs above the 60% risk cutoff and identifies one material-plant stockout within its replenishment horizon. A seven-day lead increase raises stockout threats to six; a 10% SKU stock reduction constrained by reorder points releases about PKR 171.6m (6.29% of simulated stock value). These are scenario outputs, not promised savings. FY26 actual inventory was PKR 16.952bn, and the real company-level 10% benchmark is PKR 1.695bn, not a validated release target. See `docs/decision_brief.md` for the five challenges.


## Planning outputs

[Four-month demand forecast](demand_forecast_next_4_months.csv) · [Ranked PO risk register](po_risk_register.csv) · [Replenishment proposals](replenishment_orders_16Dec2026.csv) · [KPI definitions](kpi_definitions.csv)

The demand file allocates the FY27 student dispatch forecast by calendar days across January–April 2027. This is a planning allocation with no monthly seasonality assumption. The two operational extracts use the all-plants baseline on 16 December 2026. Replenishment proposals retain zero-quantity rows for audit.

## Walk through a supplier delay

Open Decision challenge with both plants selected and choose the seven-day lead-time increase. Material stockout threats rise from 1 to 6, high-risk purchase orders from 68 to 78, and proposed replenishment from PKR 1.74m to PKR 87.28m. Open the ranked order register, check which critical receipts are due and confirm their ETAs before releasing replenishment. The modeled purchase requirement is a budget estimate.

[Source register](docs/sources.md) · [Methodology](docs/methodology.md) · [Contributions and AI use](docs/team_contributions.md)
