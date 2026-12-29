# Lucky Cement distribution network | Evidence and assumptions

## Public evidence

| Source and locator | Verified context | Use in the model |
|---|---|---|
| [PSX issuer profile](https://dps.psx.com.pk/company/LUCK/) · Business Description | Lucky Cement Limited is listed as LUCK and manufactures and markets cement. | Company and ticker. |
| [Lucky Cement interim financial statements](https://dps.psx.com.pk/download/document/264455.pdf) · Unconsolidated note 1.1 | Manufacturing facilities in Karachi and Pezu. | Plant identities. Dispatch quotas of 6,650 and 2,700 t/month are only selected-SKU teaching allocations. |
| [Annual Report 2025](https://www.psx.com.pk/psx/files-attachment/?file=258825.pdf) · Page 18 group overview, Lucky Cement segment | Karachi plant serves the southern market; the Pezu plant serves the northern market. The segment describes an export terminal at Karachi Port. | Karachi primary supply, Pezu contingency assumption. The export terminal is marked contextual and excluded from domestic flows. |
| [IPO Pakistan copyright journal](https://ipo.gov.pk/system/files/170331.pdf) · Application 2017/1681 | The historical Lucky Cement-branded OPC artwork says 50 kg net and 20 bags per tonne. | Pack size inherited from the approved BOM. |
| [US EPA AP-42](https://www.epa.gov/sites/default/files/2020-10/documents/c11s06.pdf) · Section 11.6.1 and Figure 11.6-1 | General clinker, finish grinding and bagging process. | Context only. Recipe and yields are inherited model assumptions, not proprietary company data. |
| [Milestone 2 package](https://chatgpt.com/library?file_id=libfile_910f6e9b56dc8191ae89cd201ccd07a5&account_id=personal) · approved BOM and synthetic daily data | Prior model uses one OPC SKU and the same 12 dealer regions. | The two frozen inputs are exact aggregations or selections of Milestone 2 output. |

## Model assumptions and validation requirements

| Input | Base and range | Status and rationale |
|---|---|---|
| Dealer volumes | Actual modeled month-zone gross and fulfilled quantities inherited for 36 months. Base planning demand = mean gross across Oct 2025–Sep 2026. Demand stress +20%. | DERIVED from synthetic records. Do not equate the sampled territory to national dispatch. |
| Capacity and supply | Karachi 6,650 dispatch t and 6,200 clinker t/month. Pezu 2,700 dispatch t and 2,600 clinker t/month. Karachi outage cuts its effective cap by 75%. | ASSUMED selected-product allocations. Apply the tighter of dispatch and available clinker divided by the approved clinker tonnes per finished tonne. |
| Sites and distance | Two existing-style assumed DCs and four speculative candidate DCs. Site coordinates are approximate centroids. Road km = great-circle km × 1.27 (southern) or 1.35 (Pezu), minimum 8 km. | ASSUMED. Obtain routed distance and conservatively test contracted service by carrier. The diagram connects coordinates, not roads. |
| Freight | Base PKR/tonne from mode-specific intercept and per-km slope. Tariff changes include +15% fuel on a 36% fuel share, 9% committed linehaul discount at ≥1,000 t/month and −20% Karachi-origin rates. | ASSUMED. Historical consignment freight applies per-leg minimum charges. Optimisation uses linear per-tonne consolidated rates. Validate that planned loads can attain them before adoption. |
| Storage and throughput | Site-specific storage and throughput, 5 days cycle stock and inherited proportional safety stock. Fleet of 190/170/420 equivalent direct/linehaul/final-mile trips per month. Test fleet −20%. | ASSUMED capacity. Fleet flows are divisible trip equivalents, not scheduled trucks. |
| Site economics | PKR 325k–510k/month fixed by DC. Candidate investment PKR 3.0m–4.8m, spread over 60 months. Test fixed +30%. | ASSUMED, simple monthly capital allocation excludes financing, exit costs and tax. The base redesign's incremental margin is the upper bound for additional recurring redesign-only expenses with fixed routed quantities. |
| Service | 30 h metropolitan, 48 h regional, 4 h transfer allowance. Test window −20%. | ASSUMED elapsed standards. Planning coverage means feasibly allocated volume under these windows, distinct from simulated historical OTIF. |
| Shortage and discount | Unfulfilled volume charged PKR 38,000/t in decision cost. Test half-rate. Direct Karachi commitment 600 t/month, waived in outage. Discount case requires 1,000 t DC linehaul. | ASSUMED. A low penalty may make lost demand financially preferred. Enforce a service floor in a live decision if customers must be protected. |

The two lead flows are finished goods only. Fuel, additives and MRO remain in the upstream procurement and inventory models. Source dates and model dates are independent. The map marks all 21 nodes and the port is inactive in the domestic model.
