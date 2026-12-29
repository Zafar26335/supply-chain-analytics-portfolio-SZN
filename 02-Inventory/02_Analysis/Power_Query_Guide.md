# Refresh and extend the workbook with Power Query

The Excel workbook contains the `InventoryFact` and `DataFolder` query definitions. The join was independently reproduced against the CSVs, yielding **35,072 rows**, no duplicates on the daily join key and no unmatched records. Desktop Excel refresh and worksheet load have not been executed in this environment.

**Windows shortcut:** Extract the ZIP and run `Load_InventoryFact_Windows.ps1` from PowerShell on a PC with desktop Excel. It finds the 01_Data folder, sets the parameter, attempts a native refresh, checks the row count and saves a separate `Lucky_Cement_M2_Inventory_Refreshed.xlsx` only if refresh succeeds.

**To load through Excel:**

1. Extract the ZIP and open the workbook in desktop Excel.
2. In Power Query, set the `DataFolder` parameter to the absolute path of the extracted `01_Data` folder, with no trailing slash. If your Excel edition does not list the embedded queries, create that Text parameter and paste `InventoryFact.pq` into a blank query named `InventoryFact`.
3. Load the query to a new worksheet table. Expect 35,072 rows. The query fails on duplicate keys or missing stock/site matches.
4. Save the refreshed workbook.

5. Import order headers and receipt legs as separate queries. Type identifiers as text, quantity as whole number, and dates as dates. Blank actual receipt dates and lead times are intentional for open orders. Keep them null and exclude open orders from completed-lead statistics.
6. Establish one-to-many relationships from sites/series and calendar to daily facts, and order headers to receipts by order ID. Aggregate receipt legs to series/date or order before merging into other facts. Exclude returns from sellable stock and report them independently.
7. To build native Excel slicers, create PivotTables on the relevant fact at its own grain. Insert slicers for region, item, month or scenario as applicable and connect them only to PivotTables sharing a compatible source. The delivered HTML dashboards already provide functional dashboard filters.
8. Reconcile inventory closing totals and the fill numerator and denominator against the source CSVs. The Policy Build sheet verifies the formula results against Python. For intermittent spares the empirical reorder-point quantile is imported, while EOQ, constrained lot and final trigger are independently recalculated in Excel.
