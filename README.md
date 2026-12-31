# CSV-to-BI Agent: Olist E-Commerce Analytics & Executive Power BI Suite

End-to-end portfolio project pairing an AI-assisted Python cleaning and batching workflow (`agent.py`, `tools.py`, `batch_run.py`) with a 3-page dark-themed Power BI star-schema report (`bi/olist_star_schema.pbix`).

## 1. What This Project Is
An automated data-preparation and executive reporting pipeline for the Olist Brazilian E-Commerce dataset that standardizes multi-file CSV exports, keeps raw data/backups/secrets out of Git via `.gitignore`, and turns transactional records into decision-ready KPIs.

## 2. Why We Built It
Commerce exports are split across orders, items, payments, reviews, sellers, customers, and products—often with inconsistent timestamps, missing labels, and API/batch quota limits. Manual spreadsheet cleanup is slow and error-prone, while naive BI joins distort seller volumes and review counts.

## 3. How the System Works
- **Agent & Batch Layer (`agent.py`, `tools.py`, `batch_run.py`):** Runs per-file inspection, cleaning, ID/timestamp preservation, and quota-aware batching (with pacing pauses between runs) while writing cleaned outputs outside Git tracking.
- **Star-Schema Semantic Model (`bi/olist_star_schema.pbix`):**
  - **Facts:** `fact_orders`, `Fact_orderitems`, `Fact_payments`, `fact_reviews`
  - **Dimensions:** `Dim_customers`, `Dim_products`, `Dim_sellers`, `Dim_Date`
- **Modeling Fixes:** Corrected date-to-timestamp join mismatches so date slicers behave reliably, and configured bidirectional cross-filtering between `fact_orders` and `Fact_orderitems` where seller-level diagnostics needed accurate order-to-item rollups.

## 4. What We Did
- **DAX Metrics:** `Total Revenue`, `AOV`, `Freight Ratio %`, `On-Time Delivery %`, `Unique Customers`, `Repeat Customer Rate %`, and `Total Reviews`.
- **Page 1 — Executive Overview:** Revenue, AOV, freight ratio, review rating, delivery SLA, monthly trend, payment mix, and category performance.
- **Page 2 — Supply Chain & SLA:** Freight cost/ratio diagnostics, delivery timeliness, and seller/regional fulfillment checks.
- **Page 3 — Customer & Reviews:** Review distribution (keyed to `Total Reviews`), repeat-purchase rate, and lowest-rated categories.

## 5. How It Impacts Business Decisions
- **Merchandising & Pricing:** Separates GMV and payment mix from raw line counts to spot high-margin vs. promotion-heavy categories.
- **Logistics & Seller Governance:** Pairs `Freight Ratio %` with `On-Time Delivery %` to catch lanes and sellers eroding margin.
- **Retention & CX Triage:** Links low review scores and repeat rates to specific categories so teams can prioritize QA and SLA fixes.

## 6. Dashboard Preview
![Executive Overview](screenshots/executive-overview.png)
![Supply Chain & SLA](screenshots/supply-chain-sla.png)
![Customer & Reviews](screenshots/customer-reviews.png)
## 7. Trade-Offs & Guardrails
- **Cross-filter care:** Bidirectional filtering between `fact_orders` and `Fact_orderitems` works for this model, but larger production schemas should be audited for ambiguity.
- **Repo hygiene:** Raw/cleaned CSVs, timestamped backups, virtual environments, caches, and `.env` secrets are excluded by `.gitignore`.
