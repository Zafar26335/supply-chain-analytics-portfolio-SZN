# Model, relationships and KPI rules

**Data provenance:** Company and publicly described sites are REAL. The territory, DCs, tariff inputs and service times are model assumptions. Historical transactions are synthetic using seed 42. Planner outputs are derived.

## Optimisation formulation

Use a representative month from the last 12 observed months. For each eligible path r from plant p to zone z (directly or via hub h), let x_r be tonnes. Introduce u_z ≥ 0 as uncovered demand. For each DC h, use y_h ∈ {0,1} in the location MILP, and fix y to the two existing-style sites (subject to outage) in the allocation LP. Cost c_r includes plant production, all legs' freight, hub processing and hub holding per routed tonne. Let F_h include operating fixed cost and monthly capex equivalent, and C_d be the common dealer-buffer holding cost.

Minimise ∑ c_r x_r + ∑ F_h y_h + shortage_penalty × ∑ u_z + C_d.

- For each zone, ∑ x_r arriving at z + u_z = monthly demand_z.
- Plant dispatch ≤ min(dispatch capacity, clinker allocation / approved BOM clinker intensity), scaled in outages. Karachi direct dispatched tonnes must meet the modeled minimum commitment in normal cases.
- Hub tonnes ≤ throughput_h × y_h. Hub stock proxy ∑ stock_factor_r × x_r ≤ storage_h × y_h. Hub inbound and outbound balances are enforced by a common path flow.
- For each mode, ∑ x_r × equivalent_trips_per_tonne ≤ pooled trip cap. Limit modeled paths to eligible route and service windows. Discount scenario commits at least 1,000 tonnes to linehaul.
- Operating hours are estimated travel and handling elapsed times. The model relaxes demand with an explicit penalty to show uncovered tonnes instead of hiding infeasibility of full coverage. A solver failure is different from an optimum with positive shortage.
- Baseline fixes the legacy hubs and fulfills a reservation first. It then serves the largest zones in descending demand order using local plant, legacy hub, direct overflow and alternatives in the order encoded in Python. It is a synthetic rule-based comparator.

## SQL-style keys and joins

```mermaid
erDiagram
  MONTH_ZONE ||--o{ SHIPMENT : groups
  SHIPMENT ||--o{ SHIPMENT_LEG : contains
  LANE ||--o{ SHIPMENT_LEG : identifies
  LANE ||--|| FREIGHT_RATE : prices
  PLANT ||--o{ PATH : originates
  PATH ||--o{ PLAN_FLOW : carries
  NETWORK_SCENARIO ||--o{ PLAN_FLOW : evaluates
```

Before joining, confirm uniqueness of lane and freight rate, origin and DC dimensions, and month-zone-SKU demand. Never sum zone demand or monthly fixed costs copied onto every shipment. Use their source tables for totals. Use shipment headers for tonne totals, legs for distances and carrier reconciliation. In Excel join shipment to its final leg dimension, then join demand, dispatch plant and optional DC at their own grain. Full route tonne-km and cost are already stored in the header.

## KPIs

| KPI | Formula, grain and scope |
|---|---|
| Historical freight per tonne-km | Sum shipment-level invoiced freight ÷ sum route tonne-km. Includes dispatched open consignments and full routed legs. |
| On time | Completed shipments delivered by promise ÷ completed shipments. Uses timestamps; open records excluded. |
| OTIF | Completed, on-time consignments with zero damaged bags ÷ completed shipments. Full means all dispatched bags arrived undamaged in this synthetic model. |
| Exception count | One status per consignment; late with damage is included in the late count. Open excluded from service denominator. |
| Volume / truck load | Header bags/20 gives tonnes. Leg tonnes/payload gives allocated trip equivalents; no deduplicated actual truck records exist. |
| Planning coverage | Served t / gross demand t at scenario/plan or zone grain. May differ from historical OTIF; planner routes satisfy deterministic hours. |
| DC and plant utilisation | Used throughput/storage or dispatched t / corresponding available capacity. Report closed DCs as unavailable. |
| Fleet utilisation | Used trip equivalents / available by mode. Aggregate within mode only. |
| Landed cost, PKR/t | Production + freight + handling + holding + fixed + capex equivalent, divided by served tonnes. Excludes lost-demand penalty. |
| Network decision cost | Landed cost plus modeled losses. Compare corresponding scenario baselines; treat high savings driven by lost demand penalties carefully. |
| Annualised savings | 12 × (representative-month baseline decision cost − proposed decision cost). No season-specific network commitment is guaranteed. |
| Footprint / capex | Binary open locations; sum candidate one-time capex. Existing DCs are assumed lease operations with no opening capex. |

**Limits:** Stress cases are individually reoptimised, so the dashboard shows the best adaptive response if hubs and lanes can be changed. This is not a prediction that the base footprint can switch instantly. Historic OD allocations and costs are illustrative and independently simulated conditional on inherited volume; history is not the objective's base-period ledger. Historic season indices are normalised within observed zone-calendar-year months, including partial first and last years. Transport costs excluded from the clinker requirement. Where freight has minimum loads or structural carrier costs, use actual quotes and an integer dispatch refinement. Validate the equal-volume economics before lease changes.
