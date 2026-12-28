# Lucky Cement procurement scope

| Evidence | Established fact | Application |
|---|---|---|
| [PSX issuer profile](https://dps.psx.com.pk/company/LUCK/) · Business Description | LUCK manufactures and markets cement. | Company and product context. |
| [Company interim financial statements](https://dps.psx.com.pk/download/document/264455.pdf) · note 1.1 | Lucky Cement has facilities at Karachi and Pezu. | Karachi is the selected plant. |
| [IPO Pakistan journal](https://ipo.gov.pk/system/files/170331.pdf) · application 2017/1681 | Historical OPC pack illustration specifies 50 kg and 20 bags per tonne. | Approved pack conversion. |
| [EPA AP-42 §11.6.1](https://www.epa.gov/sites/default/files/2020-10/documents/c11s06.pdf) | Generic Portland cement process, clinker and finish grinding. | Process context underlying BOM v1.0. |
| Milestone 2 approved BOM and production plan | Student-approved teaching quantities and 1,096 dated good-bag plan rows. | The copied masters and input records control the model. |

See 00_BOM/Review.md for the original evidence, item-specific low/base/high quantities and review decisions. Monthly fuel demand equals clinker kg × 0.11; the model uses the approved direct and intermediate gross usage rates for bag, gypsum, limestone, clay and iron. Internally produced clinker is exploded into its inputs. Quarry supply is modeled as contracted supply/transfer call-offs at a transfer price. Haulage is a separate service per 1,000 kg of gross limestone, assuming the quarry transfer price excludes transport. Spares follow separate monthly maintenance needs. No spare is included in physical cement composition.

| Modeled input | Base and sensitivity | Basis |
|---|---|---|
| Vendor competition | Three qualified fictional sources per category. Competitive event probability 68%. Competitive technical/commercial weights 30/70. | Assumed procurement process. The award is the highest weighted bid. |
| Contracted call-offs | Multiple operational releases on blanket arrangements can fall below master MOQ. Every release carries one line, with separate approvals, receipt legs and settlement. | Synthetic teaching grain. Quantities exactly consolidate to month-item requirements. |
| Price / FX | Assumed domestic benchmarks from the BOM. Imported quotes use modeled PKR/USD around 280 with seasonal variation. FX stress +15%. Material price stress +12%. | Teaching parameters. Tax rate 10% for illustration only. |
| Price controls | Selected lines earn 3% volume discount. Some invoices lose half of it or bill rejected units. Posted credits offset part of the excess. | Compare actual net invoices to accepted quantity at the agreed net PO price. |
| Risk and alternate | Reallocate 30% of the highest-spend supplier's lines fractionally. Alternate premium 2.5%, assumed OTIF 94%. Alternate tariff is fixed in PKR across the stress window. | Pilot assumptions, requiring actual quotes, capacity and quality tests. |
| Economic costs | Service failure penalty 9% of affected commitment, control administration 0.06% of cohort spend, residual leakage falls 75%. | Decision cost proxy. Break-even is reported in the memo. |
| Dates | 36 PO months from Oct 2023 to Sep 2026. All operational outcomes cut off on 30 Sep 2026. PRs may predate the first PO month. | Open receipts, invoices, payments and NCR actions retain blank outcome fields. |

Company identification and product context are public facts. Suppliers, FX rates, releases, quality performance, contract terms, amounts and scenario outcomes are illustrative.
