# ProcurementFact in desktop Excel

Extract the full package first. Open the workbook and set the DataFolder text parameter to the extracted 01_Data directory. Load ProcurementFact as a worksheet table. The supplied M query types currency, integer and date columns, groups GRNs by PO line, aggregates payments by invoice line, and then groups invoices by PO line. Direct header joins before aggregation would duplicate spending. Zero event totals represent an open line with no recorded event. Preserve blank source dates.

Expect 10,000 distinct PO lines. On Windows with desktop Excel, the included PowerShell loader configures the parameter and saves a separate refreshed copy only after the expected row count is confirmed. A readable copy of the query is provided if your Excel version requires manual import. Workbook totals and joins were checked computationally. Native Excel refresh remains unverified. Open 03_Dashboards/Procurement_Dashboards.html for interactive filters.
