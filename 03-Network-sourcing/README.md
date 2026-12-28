# Lucky Cement | Distribution Network Optimisation
MGT-353 · Portfolio Milestone 3 · Ordinary Portland Cement, 50 kg · Karachi/Sindh

**Decision:** Pilot the allocation change within the existing-style footprint first. It captures **PKR 5.05m/month** of the **PKR 5.50m/month** modeled redesign benefit at full base demand coverage. Replacing the footprint with Jamshoro and Thatta adds **PKR 0.45m/month** in modeled benefit after the assumed monthly capital allowance, and requires **PKR 7.30m** modeled candidate investment upfront. The Karachi outage leaves coverage at **57.3%** even after reoptimisation.

## Deliverables

| Open | Contents |
|---|---|
| [Management recommendation](docs/Management_Recommendation.pdf) | Decision, case economics, break-even considerations and rollout gate |
| [Open dashboard](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/03-Network-sourcing/dashboards/Distribution_Dashboards.html) | Explore lane performance, capacity and redesign scenarios. |
| [Excel analysis](workbook/Lucky_Cement_M3_Distribution.xlsx) | Scenario and cost reconciliation, capacity tables, worked Solver model and import audit |
| [Power Query and Solver](workbook/Power_Query_and_Solver.md) | Desktop setup and verification instructions |
| [Public evidence and assumptions](docs/Evidence_and_Assumptions.md) · [Network map](docs/Network_Map.png) | Company evidence, candidate sites and model boundaries |
| [BOM v1.0](00_BOM/Lucky_Cement_BOM_v1.0.xlsx) | Approved pack conversion and material-dependent supply constraints |
| [Model and KPIs](docs/Model_and_KPIs.md) · [Data dictionary](docs/data_dictionary.csv) | Formulation, grain, keys, units, KPI definitions and limitations |
| [Validation results](docs/validation.csv) · [Independent checks](docs/Independent_Checks.md) · [AI-use log](docs/AI_Use_Log.md) | Executed checks, worked feasible instance and development corrections |

## Dashboard decisions

### Distribution Manager
Which zone and lane should be investigated first for late or damaged consignments?
![Distribution manager dashboard](dashboards/01_Distribution_Manager.png)

### COO
Where does capacity bind, and how much service is exposed if Karachi supply falls?
![COO dashboard](dashboards/02_COO.png)

### CEO
How much value comes from reallocation, and how much requires a change in the DC footprint?
![CEO dashboard](dashboards/03_CEO.png)

[Download the three dashboard previews as a PDF](dashboards/Dashboard_Previews.pdf).

## Reproduce

Install the pinned dependencies in `requirements.txt`. Run `python src/model.py`, `python src/independent.py` and `python src/publish.py`. The model reads the approved BOM and two pinned, Milestone 2-derived input CSVs. Python writes the complete synthetic data for 36 months, 39,378 shipment headers and 67,833 legs, 33 scenario/plan rows, detailed routes, and validation. The Excel workbook is supplied ready to review, and its build source uses an additional spreadsheet authoring runtime. Apply `python src/embed_power_query.py` after rebuilding that workbook if the query definitions need to be re-embedded. Run `python src/package.py` to generate the submission ZIP.

The model uses one representative month from the final 12 months and multiplies monthly economics by 12 to annualise. It does not equate scenario-adaptive service to the resilience of a permanently fixed footprint.

Portfolio repository: [supply-chain-analytics-portfolio-SZN](https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN). The package is arranged for `03-Network-sourcing`.

Illustrative model built from public information and synthetic data. Not company internal data.
