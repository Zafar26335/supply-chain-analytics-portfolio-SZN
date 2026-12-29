# Lucky Cement | Replenishment decision
MGT-353 · Portfolio Milestone 2 · Ordinary Portland Cement, 50 kg

**Decision.** Pilot the daily reorder-point policy across a limited set of Karachi/Sindh dealer nodes, with weekly review of exceptions and working capital. Trial the plant component settings in parallel as a material availability check.

| Dealer OPC KPI | Current policy | Proposed policy |
|---|---:|---:|
| Unit fill rate | 92.02% | 99.74% |
| Stockout series-days | 970 | 36 |
| Average inventory value | PKR 20.71m | PKR 40.43m |
| Inventory turns | 108.5x | 60.3x |
| Days of supply | 3.4 | 6.1 |
| Relevant annual cost | PKR 70.58m | PKR 16.32m |

The one-year holdout begins 1 October 2025. The baseline reviews inventory every three calendar days. The proposed policy checks it daily, using lead-time demand, safety stock and an EOQ adjusted to lot sizes, minimum orders and capacity. The 95% target is a cycle-service design input. Actual unit fill rate is measured separately.

## What could reverse the decision

Across the specified scenarios, proposed dealer cost changes by PKR -93.96m to -52.18m against the corresponding baseline. At fixed base-case operating quantities, the break-even shortage-penalty multiplier is 0.08 times the assumed PKR 420 per lost bag. If shortage costs are near zero, compare the direct ordering, holding and write-off costs before approving rollout. If actual lead times and demand surge together, recalibrate safety stock using empirical lead-time demand. Review supplier disruption separately from the average service target.

## Pilot and controls

The inventory manager should check daily reorder alerts and quarantine moisture-damaged returns. The COO should review delayed receipts, plant materials at risk and exceptions by location. The CEO should monitor service gains alongside stock value and ordering cost. Compare the first four weeks with a matched control group and recalibrate before expanding.

Plant input results are conditional on the historical dealer production plan. The model flags material shortfalls. It does not simulate constrained kiln output, distributor routing or the feedback from plant shortages into dealer receipts. Confirm supplier receipt history, dealer demand, inventory write-offs, warehouse capacity and the contribution loss per unfilled bag before deploying.

Illustrative model built from public information and synthetic data. Not company internal data.

GitHub submission destination: https://github.com/Zafar26335/supply-chain-analytics-portfolio-SZN
