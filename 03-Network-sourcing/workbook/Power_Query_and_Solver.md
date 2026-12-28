# Power Query and Solver

## Shipment fact

The workbook carries the `DistributionFact` and `DataFolder` query definitions. Set `DataFolder` to the absolute path of this package's extracted `data` folder using desktop Excel, then load `DistributionFact` to a table. If the embedded definition does not appear, create a text parameter named `DataFolder` and paste the supplied `DistributionFact.pq` into a blank query. The workbook contains a materialised sample and a join audit for the full history. Desktop Excel Power Query refresh has not been executed here.

Expected count: **39,378** shipment headers. The join checks unique dimension keys, preserves shipment grain and allows a blank DC on direct routes and a blank delivered timestamp on open consignments. Cross-check shipment tonnes, bags, freight and tonne-km against `Join Audit`. Keep raw zone demand, supply caps and DC fixed costs in their own tables to prevent their duplication after joining. The query pulls the final leg dimension only. For full physical leg analysis, join `shipment_legs` to lanes separately, then aggregate to shipment before joining to the header.

## Simplex LP validation example

In `Solver Example`, use the Excel Solver add-in if available. Minimise `C6`, change `C2:C5`, constrain `B9:B10 <= C9:C10` and `B11:B12 = C11:C12`, and require nonnegative variables. Use Simplex LP. Expected flows 80, 20, 0 and 50 tonnes, total PKR 1,800. The full distribution LP and MILP were solved in Python via PuLP/CBC. The workbook independently recomputes cost and coverage for all plans.

For Excel PivotTables, use shipment-history and planning tables in separate groups at their natural grains. Add zone/year slicers to historic visuals, and scenario/plan slicers to model visuals as needed. The delivered dashboard has working filters in its HTML interface. Its PNG and PDF exports are static.
