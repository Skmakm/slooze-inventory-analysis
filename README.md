# Slooze Challenge -- Inventory Analytics for Wine & Spirits Retail

Complete inventory optimization analysis covering 7,658 products across 79 stores. Uses 6 datasets (1.05M sales records, 2.37M purchase records) to deliver ABC classification, demand forecasting, lead time analysis, EOQ optimization, and reorder point management.

---

## Quick Start

```bash
pip install -r requirements.txt
jupyter lab
```

Run notebooks in order: `01` through `06`. Notebooks 02+ depend on outputs from prior notebooks. Notebook `00` is a standalone executive summary.

**Python version:** 3.10+

---

## Project Structure

```
.
|-- data/                          # Raw CSV files (gitignored)
|-- notebooks/
|   |-- 00_executive_summary.ipynb
|   |-- 01_eda.ipynb
|   |-- 02_abc_analysis.ipynb
|   |-- 03_demand_forecasting.ipynb
|   |-- 04_lead_time_analysis.ipynb
|   |-- 05_eoq_analysis.ipynb
|   |-- 06_reorder_point.ipynb
|-- outputs/                       # Generated CSVs and PNG charts
|-- src/
|   |-- __init__.py
|   |-- constants.py              # Shared constants and config
|   |-- data_loader.py            # Data loading utilities
|-- requirements.txt
|-- README.md
```

---

## Data

Place these 6 CSV files in the `data/` directory:

| File | Rows | Description |
|------|------|-------------|
| `SalesFINAL12312016.csv` | 1,048,575 | Sales transactions, Jan 1 - Feb 29, 2016 |
| `PurchasesFINAL12312016.csv` | 2,372,474 | Purchase orders with PO/receive dates, full year 2016 |
| `BegInvFINAL12312016.csv` | 206,529 | Beginning-of-year inventory snapshot (Jan 1, 2016) |
| `EndInvFINAL12312016.csv` | 224,489 | End-of-year inventory snapshot (Dec 31, 2016) |
| `InvoicePurchases12312016.csv` | 5,543 | Invoice-level purchases with freight costs |
| `2017PurchasePricesDec.csv` | 12,261 | Product pricing and vendor mapping |

---

## Notebook Summaries

### 00 - Executive Summary

Standalone overview notebook that presents the top 5 findings and prioritized recommendations without requiring the other notebooks to be re-run. Serves as the entry point for evaluators.

---

### 01 - Exploratory Data Analysis

**File:** `notebooks/01_eda.ipynb`
**Loads:** All 6 CSV files via `load_all_data()`
**Process:**

1. Load all 6 datasets and print shapes, column types, and row counts
2. Handle missing values, duplicates, and negative numeric values
3. Compute revenue (`SalesDollars`) and profile each dataset's statistics
4. Analyze sales patterns: monthly trend, top 20 products by revenue and volume, store performance, day-of-week patterns, monthly seasonality
5. Analyze purchase patterns: monthly purchase volume vs sales overlay, top 15 vendors, vendor concentration
6. Analyze inventory: distribution of on-hand quantities, zero-stock products, inventory turnover for top 50 products
7. Cross-file consistency checks: product coverage across files, inventory equation reconciliation (BegInv + Purchases - Sales vs EndInv)
8. Overstock analysis: products with >180 days of inventory and capital tied up
9. Save summary CSVs and all charts to `outputs/`

**Key outputs:**
- `outputs/monthly_sales_summary.csv`
- `outputs/store_sales_summary.csv`
- `outputs/product_revenue_summary.csv`
- 12 PNG charts (monthly trends, top products, store performance, inventory distribution, etc.)

**Key findings:**
- Total revenue: $33.14M over 60 days across 7,658 products and 79 stores
- Top store (#34) generates 50.3x more revenue than bottom store (#3)
- 2,012 products had sales but zero ending inventory -- direct stockout risk
- 6,039 products hold >180 days of inventory, tying up $28.85M in capital
- Inventory equation discrepancy: ending inventory is 30.5M units lower than expected (possible shrinkage/waste)

---

### 02 - ABC Inventory Classification

**File:** `notebooks/02_abc_analysis.ipynb`
**Loads:** Sales, EndInv, PurchasePrices (3 of 6 files)
**Upstream dependency:** None (self-contained)
**Process:**

1. Aggregate revenue per product from 1,048,575 sales records
2. Sort products by revenue descending, compute cumulative percentage
3. Classify using vectorized `np.select`: A (top 70% of revenue), B (70-90%), C (90-100%)
4. Generate Pareto chart (bar chart with cumulative % line overlay)
5. Join ABC classes with ending inventory to compute capital allocation per class
6. Identify mismatches: overstocked C-items holding excess capital, understocked A-items at stockout risk
7. Cross-reference with product category (Wine vs Spirits)
8. Save classification to `outputs/abc_classification.csv`

**Key outputs:**
- `outputs/abc_classification.csv` (7,658 products with ABC label)
- `outputs/abc_pareto_chart.png`
- `outputs/abc_revenue_vs_inventory.png`

**Key findings:**
- 975 A-class products (12.7% of SKUs) drive 70% of revenue. Capt Morgan Spiced Rum alone: $444,811
- 5,239 C-class products (68.4% of SKUs) generate only 10% of revenue
- C-class holds $12.4M in inventory (18.1% of total) -- capital that could be reallocated
- Fastest-turning A-items have turnover >100x, indicating high stockout risk

---

### 03 - Demand Forecasting

**File:** `notebooks/03_demand_forecasting.ipynb`
**Loads:** Sales only (1 of 6 files)
**Upstream dependency:** `outputs/abc_classification.csv` from Notebook 02
**Process:**

1. Aggregate sales to weekly level (8 full weeks, Jan-Feb 2016). Drop partial weeks
2. Run Augmented Dickey-Fuller stationarity test
3. Chronological train/test split: last 2 weeks as test set
4. Fit 3 models:
   - Naive baseline (last observed value)
   - Holt-Winters Exponential Smoothing (damped additive trend, no seasonal component)
   - ARIMA(1,1,0) via `SARIMAX` with seasonal_order=(0,0,0,0)
5. Evaluate all models with MAPE and RMSE on held-out test data
6. Select best model and generate 4-week forward forecast with 95% confidence intervals
7. Per-product forecasting for top 5 A-class items
8. Annualize demand for all 7,658 products (scale 59-day sample to 365 days) for EOQ input
9. Save forecasts and annualized demand

**Key outputs:**
- `outputs/demand_forecast_aggregate.csv` (4-week aggregate forecast)
- `outputs/demand_forecast_by_product.csv` (top 5 product forecasts)
- `outputs/annual_demand_by_product.csv` (7,658 products, annualized)
- 4 PNG charts (weekly aggregation, model comparison, actual vs predicted, per-product forecasts)

**Key findings:**
- ARIMA(1,1,0) is the best model: MAPE = 7.9%, RMSE = $63K. Beats Naive (9.7%) and Holt-Winters (100%, predicted $0)
- 4-week forward forecast: ~$782K/week ($3.13M total), stable at February level
- January averaged $6.79M/week vs February's $0.80M/week (88.2% decline -- likely data artifact)
- Data limitation: only 8 weeks available. Seasonal modeling requires 2+ years. This is ARIMA, not SARIMA, because seasonal_order is (0,0,0,0)

---

### 04 - Lead Time Analysis

**File:** `notebooks/04_lead_time_analysis.ipynb`
**Loads:** Purchases, InvoicePurchases (2 of 6 files)
**Upstream dependency:** None
**Process:**

1. Compute `LeadTime = (ReceivingDate - PODate).days` from 2.37M purchase records
2. Validate: check for negative/zero/impossible lead times
3. Overall distribution analysis: mean, median, std, percentiles, IQR
4. By-vendor breakdown: mean, median, std, coefficient of variation (CV) for top 15 vendors
5. Box plot visualization of lead time distribution by vendor
6. Composite reliability ranking (speed + consistency score)
7. By-category breakdown (Wine vs Spirits)
8. Monthly trend analysis (H1 vs H2 comparison)
9. Outlier analysis: orders exceeding P95 (11 days)
10. Payment cycle analysis from InvoicePurchases (InvoiceDate to PayDate)
11. Save per-product and per-vendor lead time statistics

**Key outputs:**
- `outputs/lead_time_by_product.csv` (10,664 products with mean/std lead time)
- `outputs/lead_time_by_vendor.csv` (78 vendors with reliability scores)
- 4 PNG charts (distribution, vendor boxplot, category comparison, monthly trend)

**Key findings:**
- Lead time is consistent: mean 7.6 days, median 8 days, IQR 3 days (6-9). Zero negative values
- All top 15 vendors deliver in 7-8 days with CV 27-32%. Low vendor switching risk
- P95 lead time is 11 days. Only 3.6% of orders (85,209) are outliers
- Total supply chain cycle: 43.1 days (7.6d delivery + 35.5d payment)
- Payment cycle (35.5 days) dominates working capital. Early-payment discounts would free significant cash

---

### 05 - EOQ Analysis

**File:** `notebooks/05_eoq_analysis.ipynb`
**Loads:** Sales, Purchases, InvoicePurchases, PurchasePrices (4 of 6 files)
**Upstream dependencies:** `outputs/abc_classification.csv`, `outputs/annual_demand_by_product.csv`, `outputs/lead_time_by_product.csv`
**Process:**

1. Estimate ordering cost (S): $295.95 avg freight per PO + $50 admin = $345.95/order
2. Set holding cost rate: 20% of unit purchase price per year (H = 0.20 * PurchasePrice)
3. Compute EOQ = sqrt(2 * D * S / H) per product for all 7,658 products
4. Compute annual ordering cost, holding cost, and total cost at EOQ
5. Compare EOQ vs current average order quantities from purchase records
6. Quantify potential savings: current total cost vs EOQ total cost
7. Generate EOQ cost curves for top 3 A-items
8. Current vs EOQ scatter plot for top 80 A&B items
9. JIT feasibility assessment: filter A-items with short/reliable lead times, compare JIT weekly cost vs EOQ
10. Sensitivity analysis at 15%, 20%, 25% holding cost rates
11. Classify products: over-ordering (>1.5x EOQ), under-ordering (<0.67x EOQ), near-optimal

**Key outputs:**
- `outputs/eoq_analysis.csv` (7,146 products with EOQ, costs, savings)
- `outputs/jit_candidates.csv` (304 JIT-eligible A-items)
- 3 PNG charts (cost curves, scatter plot, sensitivity)

**Key findings:**
- All 2,415 A&B items are massively under-ordering: current avg 12 units/order vs EOQ avg 1,411 units
- Potential annual savings: $331.4M (98.4% cost reduction) from switching to EOQ-based ordering
- 304 A-items are JIT-eligible but EOQ beats JIT for all of them due to high $345.95/order cost
- EOQ is moderately sensitive to holding rate: -23% when rate goes from 15% to 25%
- Top saver: Zhenka 80 Proof -- switching from 11-unit to 4,716-unit orders saves $1.6M/year

---

### 06 - Reorder Point Analysis

**File:** `notebooks/06_reorder_point.ipynb`
**Loads:** Sales, EndInv (2 of 6 files)
**Upstream dependencies:** `outputs/abc_classification.csv`, `outputs/lead_time_by_product.csv`
**Process:**

1. Compute per-product average daily demand and standard deviation over 60-day sales period
   - Demand variability: vectorized two-step groupby (10-50x faster than nested apply)
   - CV fallback: data-driven median CV from products with actual data (not arbitrary 0.3)
2. Merge daily demand with ABC classification, lead time stats, and current inventory (EndInv)
3. Fill missing lead times with global median
4. Compute safety stock using full formula accounting for both demand and lead time variability:
   `Safety Stock = Z * sqrt(LT * sigma_demand^2 + D_avg^2 * sigma_LT^2)`
5. Compute ROP = (avg_daily_demand * avg_lead_time) + safety_stock at 95% service level
6. Flag items where current inventory < ROP
7. Generate ROP vs current inventory visualization for top 30 A-items
8. Service level sensitivity analysis: compute ROP at 90%, 95%, 99%
9. Estimate revenue at risk from below-ROP items

**Key outputs:**
- `outputs/reorder_points.csv` (2,419 A&B items with ROP at 3 service levels)
- `outputs/rop_vs_inventory.png`
- `outputs/rop_service_level.png`

**Key findings:**
- 209 items (8.6% of A&B products) are below their 95% ROP: 73 A-items and 136 B-items
- $509,156 in revenue at risk. A-class accounts for $334,715 (65.7%)
- Mean ROP at 95% service level: 208 units (median 104)
- Service level trade-off is steep: 90% to 99% SL increases mean ROP by ~40%
- Top risk: Bacardi Superior Rum Traveler ($33K at risk from 1,841-unit deficit)

---

## Key Findings (All Notebooks)

1. **975 products (12.7% of SKUs) drive 70% of revenue.** Capt Morgan Spiced Rum alone generates $444.8K in 60 days
2. **All 2,415 A&B items are under-ordering** -- avg 12 units/order vs EOQ of 1,411 units, wasting $331M annually in excess ordering costs
3. **209 items are below their reorder point** -- $509K in revenue at immediate risk, 73 of which are A-items
4. **$12.4M tied up in C-class inventory** (18.1% of total) while generating only 10% of revenue -- prime liquidation candidates
5. **Lead times are consistent at 7.6 days** (std 2.2), but the 35.5-day payment cycle dominates working capital (43.1-day total supply chain cycle)

---

## Prioritized Recommendations

| Priority | Recommendation | Estimated Impact |
|----------|---------------|------------------|
| 1 | Place emergency orders for 73 A-items below ROP | Prevent ~$509K in stockout losses |
| 2 | Switch to EOQ-based ordering for A&B items | Save ~$331M in ordering + holding costs |
| 3 | Liquidate bottom C-class inventory | Free ~$12.4M in working capital |
| 4 | Negotiate early-payment discounts with top vendors (DIAGEO, MARTIGNETTI) | Reduce 35.5-day payment cycle |
| 5 | Implement automated reorder alerts at ROP thresholds for A-items | Prevent future stockouts |

---

## Assumptions

- **ABC thresholds:** A = top 70% of cumulative revenue, B = 70-90%, C = 90-100%
- **Ordering cost (S):** $345.95 per order ($295.95 avg freight from actual data + $50 admin)
- **Holding cost rate:** 20% of unit purchase price per year
- **Default service level:** 95% (Z = 1.65) for ROP calculations
- **Annualization:** 59-day sales sample scaled to 365 days. Assumes sample period is representative
- **Demand CV fallback:** Median CV from products with sufficient data (data-driven, not arbitrary)
- **Lead time fallback:** Global median lead time for products without purchase records

---

## Dependencies

```
pandas>=2.0
numpy>=1.24
matplotlib>=3.7
seaborn>=0.12
statsmodels>=0.14
scikit-learn>=1.3
scipy>=1.11
jupyter>=1.0
```
