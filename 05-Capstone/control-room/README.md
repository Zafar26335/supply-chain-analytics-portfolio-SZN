# Pakistan operations control room

[Launch the control room](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/05-Capstone/control-room/index.html) · [Industrial digital twin](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/05-Capstone/index.html)

![Control room overview](preview.webp)

Five monitors assess supplier reliability, open orders, logistics, inventory risk and cost. The queue ranks signals using explicit rules. PO delay probabilities come from the capstone’s logistic regression trained on synthetic orders. Decisions record an owner, scenario, scope and timestamp in local browser storage. Export the log as CSV to retain the review history. Approvals are simulation records.

**Demonstration.** Select both plants and increase inbound lead time by seven days. Compare the high-risk PO count with baseline, inspect a stockout, then approve or defer the proposed response. Switch to the Karachi outage to inspect unserved tonnes by zone. This second case uses the regional monthly distribution model. Annual lane budgets and order-level exposures use different units and horizons.

Run `python 05-Capstone/control-room/build.py` from the repository root to regenerate the standalone HTML. It reuses the capstone model functions, financial and operational snapshot, and M3 outage output. Logistics paths are schematic. The five monitors use deterministic rules and the published risk model. Historical and simulated signals share the capstone snapshot date of 16 December 2026.

The monitor-and-review workflow was inspired by [Lisa Chen’s public prototype description](https://www.linkedin.com/posts/luchen824_ai-supplychain-globalsourcing-share-7542882532485390337-Bj9-).
