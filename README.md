![Lucky Cement portfolio banner](banner.png)

# Lucky Cement Supply Chain Analytics Portfolio

Syed Zafar Naveed · MGT-353 Supply Chain Analytics · IBA Karachi

This portfolio follows 50 kg bags of Ordinary Portland Cement from demand planning through inventory, distribution and procurement. The models combine public company information with synthetic operational data. Savings and service levels are scenario estimates.

## Integrated capstone

[Open the operations control room](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/05-Capstone/control-room/index.html) · [Explore the industrial digital twin](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/05-Capstone/index.html) · [Capstone data and decision brief](05-Capstone/) · [Risk and ESG](04-Risk-ESG/)

Try the seven-day supplier delay. Compare the materials facing shortages, the purchase orders to expedite and the estimated replenishment budget.

## Milestones

| Milestone | Management question | Dashboard | Analysis | Decision |
|---|---|---|---|---|
| [1 · Forecasting](01-Forecasting/) | Which forecast should guide weekly cement demand planning? | [Open dashboard](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/01-Forecasting/MGT353_Forecasting_M1_SyedZafarNaveed_LuckyCement_Dashboard.html) | [Notebook](01-Forecasting/MGT353_Forecasting_M1_SyedZafarNaveed_LuckyCement_Analysis%20%281%29.ipynb) | [Memo](01-Forecasting/MGT353_Forecasting_M1_SyedZafarNaveed_LuckyCement_Executive_Memo.pdf) |
| [2 · Inventory](02-Inventory/) | Which reorder policy improves fill rate, and how much stock does it tie up? | [Open dashboard](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/02-Inventory/03_Dashboards/Inventory_Dashboards.html) | [Workbook](02-Inventory/02_Analysis/Lucky_Cement_M2_Inventory.xlsx) | [Memo](02-Inventory/04_Reports/Management_Recommendation.pdf) |
| [3 · Distribution network](03-Network-Sourcing/) | Should the company reallocate deliveries or invest in new distribution sites? | [Open dashboard](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/03-Network-Sourcing/03_Dashboards/Distribution_Dashboards.html) | [Workbook](03-Network-Sourcing/02_Analysis/Lucky_Cement_M3_Distribution.xlsx) | [Memo](03-Network-Sourcing/04_Reports/Management_Recommendation.pdf) |
| [4 · Procurement](Portfolio_Milestone_4-Procurement_and_Sourcing_Management_Analytics/) | When does a second fuel source justify its cost? | [Open dashboard](https://raw.githack.com/Zafar26335/supply-chain-analytics-portfolio-SZN/main/Portfolio_Milestone_4-Procurement_and_Sourcing_Management_Analytics/03_Dashboards/Procurement_Dashboards.html) | [Workbook](Portfolio_Milestone_4-Procurement_and_Sourcing_Management_Analytics/02_Analysis/Lucky_Cement_M4_Procurement.xlsx) | [Memo](Portfolio_Milestone_4-Procurement_and_Sourcing_Management_Analytics/04_Reports/Management_Recommendation.pdf) |

Select **Open dashboard** to launch the interactive view. If the viewer displays an external-content notice, select **Open the page**. The inventory, distribution and procurement folders also include dashboard images for viewing directly on GitHub.

## What the models suggest

- **Forecasting.** The calendar seasonal-trend model achieved 7.71% holdout WAPE against 8.79% for the naïve baseline. An overforecasting signal supports weekly release of the 12-week plan.
- **Inventory.** A daily reorder-point policy raises modeled dealer fill from 92.02% to 99.74%, while average stock value rises from PKR 20.71 million to PKR 40.43 million. The pilot needs a working-capital limit.
- **Distribution.** Reallocating deliveries within the existing network captures PKR 5.05 million of the PKR 5.50 million monthly benefit modeled for a full redesign.
- **Procurement.** Moving 30% of the largest fuel supplier’s allocation to a qualified second source and checking invoices before payment saves an estimated PKR 9.03 million over 36 months in the base case.

## Supporting coursework

[Supply chain mapping and initial exercises](00-Initial%20Working/) · [Procurement machine learning lab](Procurement_ML_Lab.ipynb) · [Shared datasets](Data/)

[General coursework](General/) · [Team procurement analytics](Team_Procurement_Analytics/) · [Run the capstone notebook](Control_Tower_RunAll.ipynb)
