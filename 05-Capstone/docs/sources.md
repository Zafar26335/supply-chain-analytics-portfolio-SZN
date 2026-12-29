# Source register and verification
Accessed 16 December 2026. Values in the dashboard are explicitly classified.

| ID | Source | Data used | Class |
|---|---|---|---|
| S1 | Zafar - Final Financial Model - 10.12.2026.xlsx, student-supplied | FY22–26 historical financial and operational aggregates; FY27–31 forecast | Historical / student forecast |
| S2 | [Lucky Cement FY2026 annual report](https://financialfilings.com/filings/lucky-cement-limited/annual-report/2026/55070674/) | Unconsolidated FY26 sales, revenue, COGS, gross profit, market share, fuel sourcing and capacity | Public historical |
| S3 | [PSX company page](https://dps.psx.com.pk/company/LUCK) | Historical standalone sales cross-check; listing symbol | Public |
| S4 | [Lucky Cement locations](https://lucky-cement.com/en/our-locations) | Karachi and Pezu plants, domestic and export context | Public |
| S5 | [FY2025 annual report](https://financialfilings.com/filings/lucky-cement-limited/annual-report/2025/46527086/) | Solar 74.3 MW; wind 28.8 MW; WHR 56 MW; ~55% self-consumption power from renewables | Public, FY25 only |
| S6 | [Q1 FY2027 report](https://financialfilings.com/filings/lucky-cement-limited/interim-quarterly-report/2026/74883862/) | 2.64m tonnes quarterly sales (+8% YoY); announced 18.8m t future Pakistan capacity | Public actual / announced target |
| S7 | [FY26 capacity increase](https://www.brecorder.com/news/40428049) | Current capacity rose to 15.6m t | Public historical |
| S8 | Supply Chain Analytics Capstone 2026 Guidelines.pdf, pp. 1–7 | Required modules, assessment, decision challenge and presentation timing | Faculty instructions |
| S9 | models/build.py, deterministic seed 26335 | Operational material, PO, supplier, route and risk records | Synthetic |

## FY26 cross-check
| Metric | Workbook | Annual report (rounded) |
|---|---:|---:|
| Net revenue PKR bn | 136.527017 | 136.527 |
| COGS PKR bn | 85.356494 | 85.356 |
| Gross profit PKR bn | 51.170523 | 51.171 |
| Local sales kt | 6,517 | 6,517 |
| Exports kt | 3,096 | 3,096 |
| Total dispatch kt | 9,613 | 9,613 |
| PAT PKR bn | 46.629367 | 46.629 |

Other workbook figures are preserved as supplied; no independent audit is claimed. `data/financial_lineage.csv` maps every extracted field to sheet/cell. The workbook contains model outputs, not a company ERP feed. FY25 renewable indicators are not claimed to be FY26 indicators. Latest Q1 FY27 sales are contextual, not integrated into or used to rewrite the student's annual forecasts.
