# Independent checks

1. **Transportation instance.** Supply A = 100 t, B = 50 t. Demand X = 80 t, Y = 70 t. Unit costs A→X 10, A→Y 20, B→X 18, B→Y 12. Let A→X = t. The other cells are 100−t, 80−t and t−30. The feasible interval is 30≤t≤80. Total cost is 3,080−16t, so choose t=80. Flows are 80, 20, 0, 50 t and cost is PKR 1,800. An independent enumeration over integer feasible values matches the continuous endpoint.
2. **Pack conversion.** 4,989,197 synthetic 50 kg bags ÷ 20 = 249,459.85 tonnes, reconciled to independently summed shipment-header tonnes.
3. **Base MILP cost.** Sum all four route cost columns across active base MILP routes, then add DC fixed, monthly capex equivalent, dealer holding and shortage exposure once. Reproduced PKR 156,745,611.08 to within one paisa.
4. **Historical OTIF.** 27,209/39,337 completed consignments met the promise with zero damaged bags, independently evaluated from the dates and damage fields.

CBC feasibility checks use a 0.0001 numerical tolerance in tonnes or equivalent trips. These are computational checks from exported source records. The workbook includes the small case as an auditable Excel formula example.
