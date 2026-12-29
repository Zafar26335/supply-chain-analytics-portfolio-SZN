# Independent recomputation · OPC50 at D01

Raw training observations: 731 demand days and 112 fully received orders.
Demand mean 297.443228 bags/day, sample SD 109.397155. Lead-time mean 2.223214 days, sample SD 1.175653. Annual holding cost PKR 283.50/bag.

| KPI | Calculation | Recomputed | Model | Result |
|---|---|---:|---:|---|
| Safety stock | 1.644853627 × SQRT(mean_LT × sample_SD_demand² + mean_demand² × sample_SD_LT²) | 634.687328 | 634.687328 | PASS |
| Unconstrained reorder point | Mean demand × mean lead time + independently calculated safety stock | 1,295.967362 | 1,295.967362 | PASS |
| EOQ | SQRT(2 × 365 × mean demand × order cost / annual holding per unit) | 1,565.531934 | 1,565.531934 | PASS |

This is an independent computational method using raw CSVs and Python standard-library statistics. The student should be able to explain the inputs and reproduce the cells.
