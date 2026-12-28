# AI use and verification

- AI assistance covered evidence discovery, BOM construction, synthetic schema, Python code, reconciliation, Excel formulas, dashboards and drafting. The student authorized continuation after reviewing the proposed BOM in chat on 29 November 2026.
- BOM review preserved the Milestone 1 product category and dealer territory. The pack size was checked against the published product label. No proprietary formula or internal facility records were available.
- Model brief given to AI: link approved BOM v1.0 to planned good-bag output and component demand, generate reproducible daily and order-level records, separate training from holdout, and compare baseline with daily review under the specified stresses.
- Corrections made during development: normalized the approval text for CSV parsing, excluded internal clinker transfer cost from the multilevel roll-up, separated split receipts from purchase-order headers, counted holdout KPIs over the same calendar period, and left unsalable returns outside the stock ledger.
- Transaction checks were executed in Python, three calculations were recomputed separately from raw inputs, and Excel formula values were compared to Python. Power Query execution and native Excel slicers require desktop Excel. Dashboard interaction is delivered through local HTML and exported previews.
- Student confirmation was recorded for the BOM. The independent computational checks are reproducible examples for student review.
