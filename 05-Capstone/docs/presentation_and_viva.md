# 20-minute presentation and viva

## Live walkthrough
| Time | Presenter action |
|---|---|
| 0–2 min | Present slide 1; open Company & Data. State the problem: materials and fuel continuity vs working capital. |
| 2–4 min | Explain historical workbook, student projection, public reports and synthetic operational data separately. Show integration flow. |
| 4–9 min | Executive top 3 issues; demand forecast → inventory ROP and shortage → procurement supplier scorecard. Show plant filter. |
| 9–12 min | ML dashboard: training vs test, confusion matrix, risk register; identify a specific critical order and action. |
| 12–15 min | Decision Challenge: +7 day lead time and 10% stock reduction; compare baseline vs scenario. Show financial value. Be prepared for all five cases. |
| 15–20 min | Q&A. Discuss model and data limitations and next steps. |

Suggested opening: “Today we are addressing continuity and working-capital decisions for Lucky Cement's Pakistan cement operations. We have combined our historical financial model with public company evidence and explicitly simulated operational records to demonstrate an integrated decision-support system, not a live ERP deployment.”

## Likely questions
- **Why not use all actual data?** Public filings disclose annual aggregates, not PO, SKU, supplier, plant BOM or shipment transactions. Synthetic records fill the demonstration gap and are marked throughout.
- **What is the forecast method?** The student workbook uses company-specific financial assumptions including GDP-driven industry local demand and moving-average market shares. A separate naive one-step backtest uses four historical annual observations; it is not evidence that the workbook projections are accurate.
- **Why logistic regression?** Binary late/not late target, transparent probability and coefficient signs. Standardization is train-only; holdout is chronological, with boundary orders excluded.
- **What is recall?** Correctly identified late POs divided by all actually late POs; 141/(141+80) = 63.8%. False negatives matter because a critical late PO can be missed. At fixed threshold 0.60, false positives are 34.
- **What does AUC mean?** Ability to rank a randomly selected late order above a non-late order across thresholds; 0.778 on synthetic holdout. It does not prove calibrated real-world probabilities.
- **Why not accuracy alone?** Majority baseline is 60.4%; costs of missed delays and extra follow-ups differ. Choose a threshold using real validation and business loss trade-offs.
- **How does demand affect replenishment?** Daily use rises, safety stock and ROP rise, projected stock depletion speeds up, and required purchase quantity and actions recompute.
- **How is 10% inventory reduction handled?** Cut no more than baseline stock above scenario reorder point; not every SKU is eligible. Simulated 6.29% value release is more defensible than automatically cutting every item 10%.
- **Is this optimization?** No. The system implements transparent decision rules and scenario calculations, not a mathematical optimization solver.
- **Can you claim real savings?** No. Financial benchmarks and simulated opportunities are not realized benefits. The decision system would need real data validation, pilot and approval.
- **Why is FY27 annual forecast lower despite Q1 growth?** The workbook was preserved as supplied, with lower export forecast; latest Q1 disclosure is separate contextual evidence. Updating the student's forecast requires revisiting the assumptions with verified newer data.
- **Why is cement production not equal to sales?** Combined dispatches include clinker; production figure is different. The workbook projection has a small mismatch as well. We explicitly use combined dispatch as a proxy, not a verified BOM or production balance.
- **What is the real data connection?** Historical FY26 gross margin, inventory, fuel costs and dispatch mix establish the business context and financial sensitivities. The FY27 workbook volume drives the synthetic operational plan. The operational ledger is not a GL reconciliation.

Before the demo: open locally, test full screen, export CSV, reset scenario, check links, rehearse all five scenarios and assign speaker roles. Do not rely on internet access. All team members should be able to explain all modules.
