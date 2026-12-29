# Methods, limitations and KPI catalogue

## Scope and assumptions

The historic window is 1 October 2023 to 30 September 2026. The first 731 days train the policies, and 365 days are held out. All model demand, events, prices, orders, dealer locations and operating conditions are synthetic or assumed. There are 24 independently generated OPC stocking points across 12 modeled regions and 8 plant input or spare series. Split the selected market across stocking points to demonstrate heterogeneous lead times and operating constraints. Dealer volume is independently simulated and does not attempt to match Milestone 1's synthetic weekly totals.

The three-day baseline is a plausible but unverified benchmark. The proposed settings apply daily review, service-based ROP, capacity checks and EOQ-based lots. The simulator uses a lost-demand convention, so lost orders are not backlogged. No allocations are modeled. Lots may be increased to restore inventory position above the trigger within available capacity, and no order is placed when capacity cannot absorb the MOQ. Simulated scenarios use common seeded random drivers and policy-specific warm-up states. Disruption delays new orders by four days during a 40-day holdout window. The demand-volatility stress scales holdout deviations from the training mean and rounds/floors demand at zero. The 95% stress row intentionally replicates Base. Holding costs include 18% financing/handling plus 3% storage. Actual cost components and low/base/high input ranges are in the approved BOM and policy tables.

Plant component demand follows prior-day dealer replenishment orders multiplied by the approved gross BOM rates, rounded to whole kg or pieces. Equipment-linked fuel and intermittent MRO are modeled as distinct items. Plant scenarios hold production requirements fixed to isolate plant replenishment performance. A material shortage flags a production risk date and does not cancel a shipment in the dealer simulation. Returned dealer bags are assumed unsalable and excluded from inventory receipts. FIFO age thresholds are 60 days for dealer stock and 90 for plant stock. Aging write-offs are modeled, while expiry dates, actual salvage, real-time operating disruptions and supplier identities are outside scope.

For independent stochastic lead and demand, SD(DLT) = √(L × SD(d)² + mean(d)² × SD(L)²). With fixed lead time, SD(DLT) = √L × SD(d). EOQ assumes a stationary demand rate and constant ordering/holding costs. ROP uses full-receipt lead time as a conservative simplification when goods arrive in partial deliveries. Positive correlation, seasonality, weather events, intermittent demand and shelf-life restrictions can invalidate normal-demand or steady-state EOQ assumptions. For spares, the proposed trigger uses an empirical rolling demand sum over a window rounded from mean lead time. Validate against an empirical variable lead-time distribution and item criticality before use. Overlapping sample windows are not independent. The HOLDOUT comparison is a controlled simulation, not an observation of a deployed policy.

## KPI definitions

| KPI | Formula and grain | Filters and safeguards |
|---|---|---|
| Average demand and sample SD | Mean and sample SD of daily gross demand by series | Training only. Retain zero days and avoid fulfilled sales as demand. |
| Mean lead and variability | Mean calendar days to the final receipt and sample SD by series | Order-level, fully completed in training for policy estimation. One row per order. |
| Lead-time demand and safety stock | DLT = daily mean × mean lead. SS = normal quantile × SD(DLT) | Calendar units. Nominal service target is cycle service, not quantity fill. Empirical trigger for spares. |
| ROP and EOQ | Raw ROP = DLT + SS for normal items. EOQ = √(2DS/H) | Round ROP upward and cap to capacity less MOQ. Adjust EOQ to MOQ, lot multiple and capacity. |
| Position and coverage | Closing + on order − backorders. Days supply = closing / mean daily demand | Series/date or snapshot. Do not sum closing stocks across dates or mixed UOM. |
| Fill rate | Sum fulfilled / sum gross demand | Dealer bags across nodes. For plant items inspect separate UOM by series. No averaging percentages. |
| Stockout days | Count item-location days with lost demand > 0 | Affected series-days, so a date can count once per series. |
| Supplier reliability | Completed orders whose final receipt is on/before promise / completed orders | Exclude open orders and deduplicate headers. |
| Working capital | Average daily stock × unit value, summed across series | PKR proxy for average inventory invested. Scope matters. Does not include receivables or payables. |
| Turns and days of supply | Annual issued value / average inventory value. Annual days = 365 / turns. | Use same scope, cost basis and holdout period. |
| Aging and excess | Surviving FIFO units at/above aging threshold. Excess indicator = max(0, closing − ROP − policy lot). | Snapshot. Age flags do not establish physical damage or loss. |
| ABC / XYZ | Cumulative issued value bands 80%/95%. Training daily CV bands ≤0.5, ≤1.0, >1.0. | Item-location, network-wide value ranking. No addition of mixed units. |
| Relevant cost | Holding/storage + ordering + lost-unit penalties + write-offs | Holdout PKR. A modeled objective excluding purchase spend. Avoid receipt-leg duplication. |
| Plant material-risk dates | Distinct days with an unfulfilled physical component or fuel requirement | Root cause flag. Repeated component failures on a day count once for headline risk dates. |

## Relationships

```mermaid
erDiagram
  ITEM_LOCATION ||--o{ DAILY_DEMAND : has
  ITEM_LOCATION ||--o{ DAILY_INVENTORY : has
  ITEM_LOCATION ||--o{ REPLENISHMENT_ORDER : triggers
  REPLENISHMENT_ORDER ||--o{ RECEIPT_LEG : receives
  BOM_VERSION ||--o{ BOM_LINE : defines
  BOM_VERSION ||--o{ PRODUCTION_PLAN : drives
```

Join the daily facts on date + series, not on series alone. Join orders to receipts by order ID. BOM lines are versioned by parent and component. Datasets and the workbook are historical teaching outputs.
