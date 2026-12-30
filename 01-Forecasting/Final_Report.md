# Forecasting and dispatch release · Lucky Cement

**Decision.** For the illustrative Karachi/Sindh dealer territory, schedule 17,687 tonnes across the 12 weeks starting 5 October 2026. Release dispatch-linked production weekly. Keep 4,422 tonnes flexible and reserve access to a separate 212-tonne buffer.

## Forecast selection

All methods were compared on the same 12-week holdout of the synthetic weekly dataset. The calendar seasonal-trend model achieved 7.71% weighted absolute percentage error, versus 8.79% for naïve, 9.61% for seasonal naïve, 26.23% for the four-week moving average and 30.36% for exponential smoothing. Typical absolute error was 105.8 tonnes a week. The selected model overforecast by 36.3 tonnes a week on average. Its tracking signal of −4.12 breached the assumed −4 review limit, so the release decision needs a weekly bias check.

## What changes the decision?

The forward forecast totals 22,109 tonnes. A 20% demand downside would leave about 4,422 tonnes excess under a fixed commitment, tying up PKR 75.17 million at the assumed inventory cost. A 40% dispatch-capacity loss in the first two weeks leaves 661 tonnes unserved even with the buffer. At the assumed contribution of PKR 4,500 per tonne, that represents PKR 2.97 million at risk. The separate buffer requires approximately PKR 3.60 million of stock.

## Release rule

Review actual demand each week. Escalate when either of the first two weeks deviates by more than 10%, the rolling tracking signal leaves ±4, or dispatch capacity changes. Verify usable capacity with Operations before promising upside volume. The input series represents simulated territory sales, which can understate demand during stockouts. One short holdout and illustrative margins limit the precision of the financial results.

[Notebook, dataset, validation note, memo and interactive dashboard](README.md)
