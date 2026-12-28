# Measurement and relationships

## Grain

The decision fact contains exactly one record per PO release line. One PR line leads to one awarded PO line in this teaching model. Suppliers can submit competing bids. Each PO line has zero or more received delivery legs. A receipt has one inspection and can generate one invoice. An invoice can receive a credit and multiple payment allocations. Documents include separate headers even when they contain one line. Use the dashboard month as PO issue cohort; payment cashflow by month instead requires payment date. Spending values aggregate across materials in PKR. Physical quantities must remain within a comparable UOM.

```mermaid
erDiagram
  PR_LINE ||--|| RFQ : starts
  RFQ ||--o{ BID : receives
  BID ||--o| AWARD : wins
  AWARD ||--|| PO_LINE : releases
  PO_LINE ||--o{ RECEIPT_LINE : receives
  RECEIPT_LINE ||--|| INSPECTION : checks
  INSPECTION ||--o| NCR : records
  RECEIPT_LINE ||--o| INVOICE_LINE : bills
  INVOICE_LINE ||--o{ PAYMENT_ALLOCATION : settles
```

## KPIs

| Indicator | Calculation, eligible grain and interpretation |
|---|---|
| Committed spend | Ordered quantity × PO price × (1 − agreed discount), per PO line, pre-tax. |
| Invoiced spend | Sum net invoice lines and deduct posted net credits. Excludes modeled tax. |
| Paid and overdue | Cash allocations and balances include modeled tax. Overdue = positive invoice gross less gross credits and allocated payments for due dates before cut-off. |
| Negotiated savings | (Reference cost × ordered volume) − agreed commitment, per PO line. |
| Realised savings | Reference cost × accepted units associated with billed receipts − net billed value after credits. Compare savings on equal volumes; negotiated and realised values can also differ because orders are open. |
| Leakage | Excess invoice net versus accepted quantity at contract price, net of posted pretax credits. Positive residual only; sum at invoice-line grain. |
| PPV | (Gross PO price − benchmark) × ordered quantity. Positive values represent higher purchase prices. |
| Compliance | Contract-linked lines / PO lines. An off-contract line may still have an awarded quotation. |
| Procurement cycles | PO issue − PR creation, RFQ close − RFQ issue, in calendar days. Use line counts when aggregating averages. |
| OTIF | Lines with all ordered units received and accepted by promise / lines whose promise is due by cutoff. Open overdue lines fail. |
| Acceptance and lead time | Accepted/received within item; lead variance = final receipt date − promise on physically complete lines. |
| Availability | Outstanding units = ordered − received; monitor rejects independently. A short receipt or rejected input is a production exposure, not proof of kiln downtime. |
| Source concentration | Supplier commitment / item or portfolio commitment. Dominant sources have ≥50% item share; remaining suppliers below 55% OTIF are placed on performance watch. |
| Recovery | NCR closure date − raised date, calendar days, closed cases only. Open cases are reported separately. |

## Scenario design

The paired scenarios use the same due-line cohort. Each compares existing commitments against dual sourcing of the dominant fuel supplier plus tighter invoice controls. Total modeled cost = purchase commitment under shock + service penalty + residual leakage + control cost. The policy applies a 2.5% alternate premium and assumes contracted alternate prices. Failure removes the named primary supplier's on-time capacity. FX affects import lines. The material-price shock excludes haulage. The defect stress adds an independent failure risk equal to the observed NCR-line rate among previously successful obligations; overlap with other delays means the total observed failure rate does not literally double. Lead-time stress extends realised lead by 25% against the existing promise. Alternate service is assumed to hold across cases. Compute expected OTIF as a line-weighted percentage and cost penalties using line value. These are 36-month cohort values, not annual savings forecasts.

## Dashboard specifications

Procurement Manager: monthly leakage trend and supplier ranking; use the item and PO-year filters to trace matching exceptions and negotiated savings. COO: monthly OTIF, open-line ranking and quality cases; narrow to FILTER or NOZZLE to inspect maintenance spares. CEO: commitments, invoicing, payments, overdue balances, scenario costs and service; use the scenario filter to compare control spend against avoided loss. The PNGs and PDF show the portfolio-wide view, while the offline HTML supports filtering.
