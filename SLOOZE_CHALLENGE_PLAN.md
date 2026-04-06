# Slooze Challenge — Detailed Plan Review & Granular Task List

---

## PART 1: POINT-BY-POINT REVIEW OF YOUR PLAN vs ORIGINAL REQUIREMENTS

### How to read this section

Each original requirement is quoted verbatim from the GitHub repo, then your plan is evaluated against it. Verdict is one of:

- **COVERED** — your plan addresses this adequately
- **PARTIALLY COVERED** — addressed but missing something specific
- **OVERCOVERED** — your plan goes beyond what's asked (good, but prioritize core first)
- **GAP** — your plan misses this
- **RISK** — something in your plan could go wrong or waste time

---

### REQUIREMENT 1: Demand Forecasting

**Original (verbatim):**
> "Analyze historical sales data to predict future demand. Use time-series models for accuracy."

**Your plan (Phase 2) review:**

| Item in your plan | Verdict | Notes |
|---|---|---|
| Aggregate sales to weekly/monthly per product | COVERED | Correct approach |
| Focus on top 20-50 products | COVERED | Smart — sparse products break time-series |
| Moving Average as baseline | COVERED | Good baseline |
| Holt-Winters (Exponential Smoothing) | COVERED | Matches "time-series models" requirement |
| SARIMA via statsmodels | COVERED | Strong choice |
| Prophet | OVERCOVERED | Nice-to-have, not required. Only add if time permits |
| XGBoost/LightGBM | OVERCOVERED | Listed but not detailed. Skip unless Phase 7 bonus |
| Time-series cross-validation | COVERED | Critical — they said "accuracy", this proves it |
| MAPE, RMSE, MAE metrics | COVERED | Good |
| Actual vs predicted plots | COVERED | Essential |
| Forecast next 3-6 months | COVERED | Deliverable is clear |
| Model comparison table | COVERED | Shows rigor |
| Business interpretation | COVERED | "Think of this as a mini day-to-day job" — this matters |

**GAPS found:**
- **GAP: No mention of handling products with zero/sporadic sales.** The dataset has thousands of products. Many will have weeks with zero sales. Your plan says "focus on top 20-50" which is correct, but you should explicitly state what you do with the rest (e.g., simple moving average or flag as intermittent demand).
- **GAP: No mention of stationarity testing.** Before SARIMA, you need ADF test / differencing. This is a fundamental step — if you skip it, evaluators will notice.
- **GAP: Holiday/event handling.** Wine & spirits sales spike around holidays. Your plan mentions Prophet handles holidays but doesn't mention creating a holiday calendar for the other models. At minimum, add US holiday binary features for any regression-based model.

**RISK:**
- Trying 5 forecasting methods (MA, Holt-Winters, SARIMA, Prophet, XGBoost) on 20-50 products = 100-250 model fits. This can eat 6+ hours. **Pick 2-3 methods max for the core submission.**

---

### REQUIREMENT 2: ABC Analysis

**Original (verbatim):**
> "Classify inventory into A (high value), B (moderate), and C (low priority) categories. Prioritize high-value inventory management."

**Your plan (Phase 3) review:**

| Item in your plan | Verdict | Notes |
|---|---|---|
| Group by product, sum revenue, sort, cumulative % | COVERED | Standard correct approach |
| A=70%, B=20%, C=10% thresholds | COVERED | Industry standard |
| Dual-criteria ABC (revenue + volume) | OVERCOVERED | Good differentiator, but do standard first |
| ABC-XYZ overlay with CV | OVERCOVERED | Impressive but time-intensive |
| Pareto chart | COVERED | Evaluators expect this |
| Business recommendations per tier | COVERED | Matches "prioritize high-value" |

**GAPS found:**
- **GAP: No mention of WHICH revenue to use.** SalesFINAL has SalesPrice and SalesQuantity. You need to explicitly compute `Revenue = SalesQuantity * SalesPrice` (or `SalesDollars` if that column exists). Verify the actual column names from the dataset.
- **GAP: No mention of time period.** ABC classification over what period? Full dataset? Last 12 months? Last 6 months? Recent data is more relevant for current inventory decisions. State and justify your choice.
- **GAP: No connection to inventory files.** The requirement says "classify **inventory**" — you should join ABC results with BegInvFINAL/EndInvFINAL to show current inventory value tied up in each category. This is the "prioritize" part.

---

### REQUIREMENT 3: Economic Order Quantity (EOQ)

**Original (verbatim):**
> "Calculate optimal order quantity to minimize ordering & carrying costs. Implement just-in-time inventory practices where feasible."

**Your plan (Phase 4) review:**

| Item in your plan | Verdict | Notes |
|---|---|---|
| EOQ formula: sqrt(2DS/H) | COVERED | Correct |
| Per-product EOQ | COVERED | Critical — global EOQ is wrong |
| Estimating ordering cost S ($50-500) | PARTIALLY COVERED | Need to justify the estimate, not just pick a range |
| Holding cost H as 20% of unit cost | COVERED | Industry standard, document it |
| Sensitivity analysis | OVERCOVERED | Nice touch if time permits |
| EOQ vs current order quantities comparison | COVERED | Shows practical value |
| Cost curve visualization | COVERED | Classic EOQ visual |
| Limitations acknowledgment | COVERED | Shows maturity |

**GAPS found:**
- **CRITICAL GAP: "Implement just-in-time inventory practices where feasible" is in the requirement but NOT in your plan.** Your plan mentions JIT in Phase 4 title area but never explains what you'll actually do. You need to: (a) identify products suitable for JIT (high-volume, reliable suppliers, short lead times), (b) compare JIT vs EOQ approach for those products, (c) recommend which products should switch to JIT. This is explicitly asked for.
- **GAP: No mention of using PurchasesFINAL or InvoicePurchases to derive actual ordering costs.** The data may contain enough info to estimate real ordering patterns instead of guessing $50-500.
- **GAP: 2017PurchasePricesDec.csv is listed in your dataset table but never referenced in any phase.** This file gives you unit purchase costs — essential for calculating H (holding cost = % of unit cost). Your plan should explicitly say: "Use 2017PurchasePricesDec.csv Price column as unit cost for H calculation."

---

### REQUIREMENT 4: Reorder Point Analysis

**Original (verbatim):**
> "Determine reorder points for each product to avoid stockouts. Factor in lead time to ensure continuity."

**Your plan (Phase 5) review:**

| Item in your plan | Verdict | Notes |
|---|---|---|
| ROP = (Avg Daily Demand x Lead Time) + Safety Stock | COVERED | Correct formula |
| Safety Stock with Z-score | COVERED | Proper statistical approach |
| Service level options (90/95/99%) | COVERED | Shows understanding |
| Per-product calculation | COVERED | Matches "for each product" |
| Service level sensitivity plot | OVERCOVERED | Good visual |
| Compare to actual stockouts | COVERED | Validates the analysis |
| Per-vendor analysis | OVERCOVERED | Nice depth |

**GAPS found:**
- **GAP: "Factor in lead time" is explicitly required but your plan computes lead time in Phase 6, AFTER Phase 5.** Your execution order is wrong. Lead time calculation (Phase 6) must happen BEFORE or DURING reorder point analysis (Phase 5), because ROP depends on lead time. Either merge them or reorder.
- **GAP: No mention of lead time variability in the safety stock formula.** The full formula accounting for both demand AND lead time variability is:
  ```
  Safety Stock = Z * sqrt(LT * sigma_demand^2 + D_avg^2 * sigma_LT^2)
  ```
  Your plan uses the simpler version. Use the full version — it's more correct and the data supports it.
- **GAP: No mention of what to do when lead time data is missing for a product.** Some products may not have purchase records. State your fallback (use category average, global average, etc.).

---

### REQUIREMENT 5: Lead Time Analysis

**Original (verbatim):**
> "Optimize supply chain efficiency by assessing material procurement timelines. Reduce waiting periods for production inputs."

**Your plan (Phase 6) review:**

| Item in your plan | Verdict | Notes |
|---|---|---|
| LeadTime = ReceivingDate - PODate | COVERED | Correct |
| By vendor analysis | COVERED | Key dimension |
| By product/category | COVERED | Good |
| Over time trend | COVERED | Shows if suppliers are improving/degrading |
| Variability analysis | COVERED | Ties to safety stock |
| Box plots by vendor | COVERED | Good viz choice |
| Lead time distribution | COVERED | Good |
| Vendor reliability ranking | COVERED | Practical output |

**GAPS found:**
- **GAP: "Reduce waiting periods" requires RECOMMENDATIONS, not just analysis.** Your plan describes analysis well but the recommendation section is thin. You need concrete suggestions: consolidate orders with faster vendors, identify alternative suppliers for slow categories, flag vendors whose lead time is worsening over time.
- **GAP: No data validation step.** Negative lead times (ReceivingDate before PODate) can exist due to data entry errors. You need to handle this explicitly: filter, flag, or investigate.
- **GAP: No mention of connecting lead time findings BACK to reorder points.** The whole point of lead time analysis is to feed into ROP. Show this connection explicitly.

---

### REQUIREMENT 6: Additional Analysis

**Original (verbatim):**
> "Any other aspects/analysis/trends that you can bring to the table."

**Your plan (Phase 7) review:**

| Item in your plan | Verdict | Notes |
|---|---|---|
| Seasonal decomposition (STL) | GOOD | Relevant to wine & spirits |
| Inventory turnover | GOOD | Directly tied to inventory optimization |
| Dead stock identification | GOOD | Practical, dollar-value insight |
| Price elasticity | RISKY | Requires price variation in data — may not exist |
| Vendor scorecard | GOOD | Actionable |
| Stockout impact analysis | GOOD | Dollar-value insight |
| Customer segmentation / RFM | RISKY | Data likely doesn't have customer-level info |
| Interactive dashboard | GOOD | "Creativity" differentiator |

**Notes:**
- Price elasticity (item 4) depends on whether the same product was sold at different prices. In retail liquor, prices are often fixed. Verify before committing time.
- RFM / Customer segmentation (item 7) is almost certainly not possible — the dataset description mentions products, stores, vendors, but NOT customers. **Remove this from the plan to avoid wasting time.**
- You list 8 bonus items. Pick 3 max. Recommended: Dead Stock + Stockout Impact + Inventory Turnover (all produce dollar figures, all are practical).

---

### REQUIREMENT 7: Submission Format

**Original (verbatim):**
> "Upload your code (Python files, Jupyter notebooks) to GitHub or share it as a zip file. Please make sure to include instructions to run your code locally."

**Your plan (Phase 0, Phase 8) review:**

| Item in your plan | Verdict | Notes |
|---|---|---|
| Clean project structure | COVERED | Good |
| requirements.txt | COVERED | Essential |
| README with setup instructions | COVERED | Matches requirement exactly |
| .gitignore for data | COVERED | Smart — data is 65MB |
| Notebook structure per task | COVERED | Clear organization |
| src/ with reusable modules | OVERCOVERED | Nice but don't over-engineer. Simple is fine |

**GAPS found:**
- **GAP: No mention of Python version.** Specify `python >= 3.9` or whatever you'll use.
- **GAP: No mention of a `setup.sh` or single command to run everything.** "Instructions to run locally" should be dead simple: `pip install -r requirements.txt && jupyter notebook`. State this explicitly in README.
- **GAP: No mention of data download instructions.** The data is on Kaggle (requires account). Your README must include: how to get the data, where to put it, or provide a download script.

---

### EVALUATION CRITERIA (verbatim from repo)

> "Creativity in your data analysis approach and depth in your insights will be rewarded. Think of this as a mini day-to-day job at Slooze."

**What this means for your plan:**
- "Creativity" = bonus insights, unexpected findings, novel visualizations. Your Phase 7 covers this.
- "Depth" = don't just compute numbers — explain what they mean for the business. Your plan mentions this throughout. Good.
- "Mini day-to-day job" = **practical, actionable analysis. Not academic.** This is the most important phrase. They want someone who would produce useful daily/weekly reports, not a thesis. Keep everything tied to decisions they can make.

---

## PART 2: WHAT IS CORE vs EXTRA

### CORE (Must Do — These are explicitly asked for)

| # | Task | Source Requirement | Non-Negotiable Deliverables |
|---|------|-------------------|-----------------------------|
| C1 | Project setup + README with run instructions | Submission requirement | Working repo, requirements.txt, data instructions |
| C2 | Data loading, cleaning, validation | Prerequisite for everything | Clean data pipeline, documented decisions |
| C3 | Exploratory Data Analysis | Foundation — not explicitly listed but required for all tasks | Key stats, distributions, data quality report |
| C4 | Demand Forecasting with time-series | Task 1 | 2-3 models compared, metrics, forecast plot, business interpretation |
| C5 | ABC Analysis | Task 2 | A/B/C classification, Pareto chart, recommendations per tier |
| C6 | EOQ Analysis + JIT recommendations | Task 3 | Per-product EOQ, cost curves, JIT feasibility assessment |
| C7 | Reorder Point Analysis | Task 4 | Per-product ROP with safety stock, service level analysis |
| C8 | Lead Time Analysis | Task 5 | Vendor lead times, variability, reliability ranking, recommendations |
| C9 | Cross-analysis connections | Implicit in all tasks | Lead time feeds ROP, ABC informs EOQ priority, forecast feeds ROP |
| C10 | Business storytelling | "Think of this as a mini day-to-day job" | Every analysis ends with "so what" and actionable recommendation |

### EXTRA (Differentiators — Do after all core is solid)

| # | Task | Why it helps | Priority |
|---|------|-------------|----------|
| E1 | ABC-XYZ overlay | Shows advanced inventory knowledge | High |
| E2 | Stockout revenue impact ($ quantified) | Dollar figures impress | High |
| E3 | Dead stock capital analysis | Actionable, practical | High |
| E4 | Inventory turnover by category | Standard retail KPI | Medium |
| E5 | Seasonal decomposition (STL) | Wine & spirits relevance | Medium |
| E6 | Vendor scorecard (composite) | Operational output | Medium |
| E7 | Monte Carlo reorder simulation | Visually impressive | Low |
| E8 | Interactive Plotly/Streamlit dashboard | "Creativity" points | Low |
| E9 | Seasonal EOQ adjustments | Academic, time-heavy | Low |
| E10 | Substitution/cannibalization analysis | Impressive but may not have data | Low |

---

## PART 3: EXECUTION ORDER FIX

Your plan has a dependency error. Here is the corrected order:

```
Phase 0: Setup                    (no dependencies)
Phase 1: EDA                      (depends on: Phase 0)
Phase 2: ABC Analysis             (depends on: Phase 1) ← MOVED UP — needed by EOQ
Phase 3: Lead Time Analysis       (depends on: Phase 1) ← MOVED UP — needed by ROP
Phase 4: Demand Forecasting       (depends on: Phase 1)
Phase 5: EOQ Analysis             (depends on: Phase 2 ABC, Phase 4 demand estimates)
Phase 6: Reorder Point Analysis   (depends on: Phase 3 lead times, Phase 4 demand)
Phase 7: Bonus Insights           (depends on: all above)
Phase 8: Polish & Submit          (depends on: all above)
```

**Why this order:**
- ABC must come before EOQ because you should prioritize EOQ calculations for A-items
- Lead time must come before Reorder Point because ROP formula requires lead time
- Demand forecasting feeds into both EOQ (annual demand D) and ROP (average daily demand)

---

## PART 4: GRANULAR TASK LIST

Every task below is atomic — one clear action, one clear output.

---

### PHASE 0: PROJECT SETUP [CORE]

**Estimated time: 30-45 min**

- [ ] **0.1** Create project directory structure:
  ```
  slooze-analysis/
  ├── data/
  ├── notebooks/
  ├── src/
  ├── outputs/
  ├── requirements.txt
  ├── README.md
  └── .gitignore
  ```
- [ ] **0.2** Create `.gitignore` with entries: `data/*.csv`, `__pycache__/`, `.ipynb_checkpoints/`, `*.pyc`, `.env`
- [ ] **0.3** Create `requirements.txt`:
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
- [ ] **0.4** Initialize git repo: `git init && git add . && git commit -m "Initial project setup"`
- [ ] **0.5** Download dataset from Kaggle, place all 6 CSVs in `data/` directory
- [ ] **0.6** Verify all 6 files are present and loadable:
  - `SalesFINAL12312016.csv`
  - `PurchasesFINAL12312016.csv`
  - `BegInvFINAL12312016.csv`
  - `EndInvFINAL12312016.csv`
  - `InvoicePurchases12312016.csv`
  - `2017PurchasePricesDec.csv`
- [ ] **0.7** Create `src/__init__.py` (empty)
- [ ] **0.8** Create `src/data_loader.py` with function `load_all_data(data_dir)` that:
  - Loads all 6 CSVs
  - Parses date columns to datetime (SalesDate, PODate, ReceivingDate, startDate, endDate)
  - Returns a dict of DataFrames
- [ ] **0.9** Create `src/constants.py` with:
  - `DATA_DIR` path
  - `OUTPUT_DIR` path
  - ABC thresholds (A=0.7, B=0.9, C=1.0)
  - Default service level Z-scores (90%=1.28, 95%=1.65, 99%=2.33)
- [ ] **0.10** Write initial `README.md` with:
  - Project title
  - Setup instructions (Python version, pip install, data download steps)
  - How to run: `jupyter notebook`
  - Notebook descriptions (placeholder — fill in Phase 8)

---

### PHASE 1: EXPLORATORY DATA ANALYSIS [CORE]

**Estimated time: 2.5-3 hours**
**Notebook: `notebooks/01_eda.ipynb`**

#### 1A: Data Profiling (every file)

- [ ] **1.1** For each of the 6 CSVs, print and document:
  - Shape (rows, columns)
  - Column names and dtypes
  - Null counts per column
  - Unique value counts for categorical columns
  - Basic stats (min, max, mean, median) for numerical columns
- [ ] **1.2** Identify and document the date range of the dataset:
  - Sales: min(SalesDate) to max(SalesDate)
  - Purchases: min(PODate) to max(PODate)
  - Inventory snapshots: what date do BegInv and EndInv represent?
- [ ] **1.3** Count unique entities:
  - Number of unique products (by Brand or Description)
  - Number of unique stores
  - Number of unique vendors
- [ ] **1.4** Data quality checks — identify and document:
  - Negative quantities or prices (flag, decide: drop or investigate)
  - Null values in critical columns (SalesQuantity, SalesPrice, PODate, ReceivingDate)
  - Duplicate rows
  - Future dates or dates outside expected range
  - Negative lead times (ReceivingDate < PODate)
- [ ] **1.5** Create a data quality summary table: file, total rows, rows with issues, % clean

#### 1B: Sales Analysis

- [ ] **1.6** Compute `Revenue = SalesQuantity * SalesPrice` (or identify if a SalesDollars column already exists)
- [ ] **1.7** Plot: **Monthly total revenue over time** (line chart). Annotate trend direction
- [ ] **1.8** Plot: **Top 20 products by total revenue** (horizontal bar chart)
- [ ] **1.9** Plot: **Top 20 products by total units sold** (horizontal bar chart). Note if top-revenue and top-volume lists differ
- [ ] **1.10** Plot: **Sales by store** (bar chart). Identify top/bottom performing stores
- [ ] **1.11** Plot: **Day-of-week sales pattern** (bar chart of avg daily sales by weekday)
- [ ] **1.12** Plot: **Monthly sales pattern** (bar chart of avg monthly sales). Identify seasonal peaks
- [ ] **1.13** Write 3-5 bullet point summary of sales findings under the charts

#### 1C: Purchase Analysis

- [ ] **1.14** Plot: **Monthly purchase volume over time** (line chart)
- [ ] **1.15** Plot: **Top 15 vendors by total purchase dollars** (bar chart)
- [ ] **1.16** Compute vendor concentration: top 5 vendors as % of total purchases. Is the company over-reliant on few vendors?
- [ ] **1.17** Overlay: **Monthly sales vs monthly purchases on same chart**. Are purchases tracking sales? Lag?
- [ ] **1.18** Write 3-5 bullet point summary of purchase findings

#### 1D: Inventory Analysis

- [ ] **1.19** Compute total inventory value: `onHand * Price` for BegInv and EndInv
- [ ] **1.20** Plot: **Distribution of inventory on-hand quantities** (histogram, log scale if skewed)
- [ ] **1.21** Identify potential **stockout products**: items in EndInv with onHand=0 that had sales during the period
- [ ] **1.22** Identify potential **overstock products**: items in EndInv with high onHand but low/zero sales
- [ ] **1.23** Compute **inventory turnover** = Total Sales / Average Inventory for top 50 products
- [ ] **1.24** Write 3-5 bullet point summary of inventory findings

#### 1E: Cross-File Consistency

- [ ] **1.25** Verify products exist across files: are all products in Sales also in Inventory? Any orphan records?
- [ ] **1.26** Check inventory equation where possible: `BegInv + Purchases - Sales ≈ EndInv`. Compute and report the discrepancy (shrinkage/waste)
- [ ] **1.27** Write a markdown cell: "Key Findings from EDA" — 10 bullet points summarizing the most important discoveries that will inform subsequent analysis

---

### PHASE 2: ABC ANALYSIS [CORE]

**Estimated time: 1.5-2 hours**
**Notebook: `notebooks/02_abc_analysis.ipynb`**

- [ ] **2.1** Decide and document the time period for ABC classification (recommend: full dataset, or most recent 12 months if multi-year data)
- [ ] **2.2** Aggregate: group by product (Brand or Description), compute total revenue
- [ ] **2.3** Sort by revenue descending, compute cumulative revenue %
- [ ] **2.4** Classify: A (cumulative up to 70%), B (70-90%), C (90-100%)
- [ ] **2.5** Output table: count of products in each class, % of products, % of revenue
  ```
  Example: A = 50 products (5%), 70% revenue
           B = 200 products (20%), 20% revenue
           C = 750 products (75%), 10% revenue
  ```
- [ ] **2.6** Plot: **Pareto chart** — bar chart of product revenue (sorted) with cumulative % line overlay
- [ ] **2.7** Join ABC classification with EndInvFINAL to show:
  - Total inventory value tied up in A vs B vs C items
  - Average on-hand quantity per class
- [ ] **2.8** Plot: **Inventory value by ABC class** (stacked bar or pie)
- [ ] **2.9** Identify mismatches: high-inventory C-items (capital waste), low-inventory A-items (stockout risk)
- [ ] **2.10** Write recommendations:
  - A-items: tight inventory control, frequent review, accurate demand forecasting
  - B-items: moderate controls, periodic review
  - C-items: simplify, bulk order, consider discontinuing lowest performers
- [ ] **2.11** Save ABC classification to `outputs/abc_classification.csv` (will be reused in EOQ and ROP phases)
- [ ] **2.12** [EXTRA] If time: compute CV (coefficient of variation) per product monthly sales, classify X/Y/Z, create 3x3 ABC-XYZ matrix

---

### PHASE 3: LEAD TIME ANALYSIS [CORE]

**Estimated time: 1.5-2 hours**
**Notebook: `notebooks/03_lead_time_analysis.ipynb`**

- [ ] **3.1** Compute lead time: `LeadTime_days = (ReceivingDate - PODate).dt.days` from PurchasesFINAL
- [ ] **3.2** Data validation: check for and handle negative lead times (ReceivingDate before PODate). Document count and decision (drop/cap at 0/investigate)
- [ ] **3.3** Compute overall lead time stats: mean, median, std, min, max, percentiles (25th, 75th, 95th)
- [ ] **3.4** Plot: **Lead time distribution** (histogram with mean/median vertical lines)
- [ ] **3.5** Compute lead time stats **by vendor**: mean, median, std, count of orders
- [ ] **3.6** Plot: **Box plot of lead time by top 15 vendors** (sorted by median lead time)
- [ ] **3.7** Compute lead time stats **by product category** (if Classification column exists)
- [ ] **3.8** Plot: **Lead time trend over time** (monthly average lead time, line chart). Is it improving or worsening?
- [ ] **3.9** Compute **lead time variability by vendor**: std and CV. High variability = unreliable
- [ ] **3.10** Create **vendor reliability ranking**: sort by (low median lead time + low variability). Output table
- [ ] **3.11** Identify **outlier orders**: lead time > 95th percentile. Which vendors/products? Patterns?
- [ ] **3.12** Save lead time summary by product to `outputs/lead_time_by_product.csv` (mean, std per product — needed for Phase 6 ROP)
- [ ] **3.13** Save lead time summary by vendor to `outputs/lead_time_by_vendor.csv`
- [ ] **3.14** Write recommendations:
  - Name the fastest and most reliable vendors
  - Name vendors with worsening lead times — suggest review/replacement
  - Quantify: "Reducing average lead time from X to Y days would reduce safety stock by Z units across the portfolio"

---

### PHASE 4: DEMAND FORECASTING [CORE]

**Estimated time: 3-4 hours**
**Notebook: `notebooks/04_demand_forecasting.ipynb`**

#### 4A: Data Preparation

- [ ] **4.1** Aggregate SalesFINAL to **weekly total sales** (quantity and revenue). Weekly is better than monthly (more data points) and better than daily (less noise)
- [ ] **4.2** Aggregate to **monthly total sales** as well (for simpler models and visualization)
- [ ] **4.3** Identify the **top 10 products by revenue** (from ABC analysis). These are the products worth individual forecasting
- [ ] **4.4** For each top-10 product, create a weekly sales time series. Fill missing weeks with 0
- [ ] **4.5** Plot: **Weekly sales for top 5 products** (line charts, one per product or subplots)
- [ ] **4.6** Perform **stationarity test** (Augmented Dickey-Fuller) on overall weekly sales. Document result: stationary or needs differencing

#### 4B: Model 1 — Holt-Winters (Exponential Smoothing)

- [ ] **4.7** Split data: use last 8-12 weeks as test set, rest as training
- [ ] **4.8** Fit Holt-Winters (`ExponentialSmoothing` from statsmodels) on overall weekly sales:
  - Try: trend='add', seasonal='add', seasonal_periods=52 (weekly data, annual seasonality)
  - If data is shorter than 2 full seasonal cycles, use monthly data with seasonal_periods=12
- [ ] **4.9** Generate forecast for test period
- [ ] **4.10** Compute metrics: MAPE, RMSE, MAE on test set
- [ ] **4.11** Plot: actual vs predicted on test set

#### 4C: Model 2 — SARIMA

- [ ] **4.12** Use `auto_arima` from pmdarima (or manually test orders) to find best (p,d,q)(P,D,Q,s) — add `pmdarima` to requirements.txt
- [ ] **4.13** If pmdarima is not available, manually test SARIMA(1,1,1)(1,1,1,12) on monthly data as a reasonable default
- [ ] **4.14** Fit SARIMA on training data
- [ ] **4.15** Generate forecast for test period
- [ ] **4.16** Compute metrics: MAPE, RMSE, MAE on test set
- [ ] **4.17** Plot: actual vs predicted on test set with confidence intervals

#### 4D: Model 3 — Simple Moving Average (Baseline)

- [ ] **4.18** Compute 4-week and 8-week moving average forecasts
- [ ] **4.19** Compute metrics: MAPE, RMSE, MAE on test set
- [ ] **4.20** This is your baseline — other models should beat it. If they don't, the data may not have strong patterns

#### 4E: Comparison & Final Forecast

- [ ] **4.21** Create **model comparison table**:
  ```
  | Model              | MAPE  | RMSE  | MAE   |
  |--------------------|-------|-------|-------|
  | Moving Average (4w)| X%    | X     | X     |
  | Moving Average (8w)| X%    | X     | X     |
  | Holt-Winters       | X%    | X     | X     |
  | SARIMA             | X%    | X     | X     |
  ```
- [ ] **4.22** Select the best model based on MAPE (lowest error wins)
- [ ] **4.23** Refit best model on FULL dataset
- [ ] **4.24** Generate **3-month ahead forecast** with confidence intervals
- [ ] **4.25** Plot: **Historical sales + 3-month forecast** with confidence bands
- [ ] **4.26** Repeat best model for top 5 individual products (brief — one plot with subplots)
- [ ] **4.27** Save forecasted demand to `outputs/demand_forecast.csv` (needed for EOQ and ROP)
- [ ] **4.28** Write business interpretation:
  - Overall demand trend: growing, stable, or declining?
  - Seasonal peaks: which months? Tie to business events (holidays, etc.)
  - Per-product: any products growing faster than others?
  - Recommendation: "Pre-stock A-items by [month] to meet forecasted peak demand of [X units]"

---

### PHASE 5: EOQ ANALYSIS [CORE]

**Estimated time: 1.5-2 hours**
**Notebook: `notebooks/05_eoq_analysis.ipynb`**

- [ ] **5.1** Load inputs:
  - Annual demand (D) from: demand forecast (Phase 4) or annualized actual sales
  - Unit cost from: `2017PurchasePricesDec.csv` Price column
  - ABC classification from: `outputs/abc_classification.csv`
- [ ] **5.2** Document assumptions clearly in a markdown cell:
  - Ordering cost (S): state your estimate and justification (e.g., $100 per order based on industry average for small-to-mid retail)
  - Holding cost rate: 20% of unit cost per year (industry standard for warehoused goods)
  - H per unit = 0.20 * unit_cost
- [ ] **5.3** Compute EOQ for each product (or at minimum, all A and B items):
  ```python
  EOQ = np.sqrt((2 * D * S) / H)
  ```
- [ ] **5.4** Compute associated costs at EOQ:
  - Annual ordering cost = (D / EOQ) * S
  - Annual holding cost = (EOQ / 2) * H
  - Total cost = ordering + holding
- [ ] **5.5** Compute current order quantities from PurchasesFINAL (average order size per product)
- [ ] **5.6** Create comparison table: Product | Current Avg Order Qty | EOQ | Current Total Cost | EOQ Total Cost | Savings
- [ ] **5.7** Sum total potential savings across all products. This is your headline number
- [ ] **5.8** Plot: **EOQ cost curves for top 3 A-items** (x-axis: order quantity, y-axis: ordering cost + holding cost + total cost, with EOQ marked at the minimum)
- [ ] **5.9** Plot: **Current order qty vs EOQ** scatter plot for top 50 products (points above diagonal = over-ordering, below = under-ordering)
- [ ] **5.10** **JIT feasibility assessment** (REQUIRED by the task):
  - Filter products where: ABC class = A, lead time < median lead time, lead time variability is low (CV < 0.3), vendor is reliable
  - For these products, compare JIT cost (ordering cost of frequent small orders) vs EOQ cost
  - Recommend: "Products [X, Y, Z] are candidates for JIT ordering based on short, reliable lead times and high demand"
  - For remaining products: "EOQ-based ordering is more appropriate due to [long/variable lead times]"
- [ ] **5.11** Sensitivity analysis: compute EOQ at holding cost rates of 15%, 20%, 25%. Show how EOQ changes. One table is enough
- [ ] **5.12** Write recommendations:
  - "Switching to EOQ-based ordering for A-items could save ~$X annually"
  - "Products [list] are suitable for JIT practices"
  - "Current over-ordering of [products] ties up ~$X in excess inventory"

---

### PHASE 6: REORDER POINT ANALYSIS [CORE]

**Estimated time: 1.5-2 hours**
**Notebook: `notebooks/06_reorder_point.ipynb`**

- [ ] **6.1** Load inputs:
  - Average daily demand per product (from sales data)
  - Demand standard deviation per product (daily)
  - Lead time mean and std per product (from `outputs/lead_time_by_product.csv`, Phase 3)
  - ABC classification (from Phase 2)
- [ ] **6.2** For products missing lead time data: use category average lead time. Document this fallback
- [ ] **6.3** Choose default service level: 95% (Z = 1.65). Justify: standard for retail
- [ ] **6.4** Compute Safety Stock using the full formula (accounts for both demand and lead time variability):
  ```python
  safety_stock = Z * np.sqrt(
      avg_lead_time * demand_std**2 + avg_demand**2 * lead_time_std**2
  )
  ```
- [ ] **6.5** Compute Reorder Point:
  ```python
  ROP = (avg_daily_demand * avg_lead_time) + safety_stock
  ```
- [ ] **6.6** Compute ROP for all A-items and B-items (C-items: use simplified formula or global average)
- [ ] **6.7** Output table: Product | Avg Daily Demand | Avg Lead Time | Safety Stock | Reorder Point | Current Inventory
- [ ] **6.8** Flag products where current EndInv quantity < ROP → these need immediate reordering
- [ ] **6.9** Plot: **ROP vs current inventory for top 30 products** (bar chart with ROP as a horizontal line per product)
- [ ] **6.10** Service level sensitivity: compute ROP at 90%, 95%, 99% for top 10 A-items. Show in a table
- [ ] **6.11** Plot: **Service level vs safety stock cost** for a representative A-item (line chart showing the cost of going from 90% to 99%)
- [ ] **6.12** Backtest: using historical data, simulate how many stockouts would have been prevented if ROP was in place
  - Count days where EndInv went to 0 (or below ROP)
  - Estimate revenue protected
- [ ] **6.13** Save ROP results to `outputs/reorder_points.csv`
- [ ] **6.14** Write recommendations:
  - "X products are currently below their reorder point and need immediate restocking"
  - "Implementing 95% service level ROP across A-items would prevent ~Y stockout events, protecting ~$Z in revenue"
  - "For A-items, recommend automated reorder alerts at ROP thresholds"

---

### PHASE 7: BONUS INSIGHTS [EXTRA — Pick 2-3]

**Estimated time: 2-3 hours**
**Notebook: `notebooks/07_bonus_insights.ipynb`**

#### Option A: Dead Stock Analysis (RECOMMENDED — 45 min)

- [ ] **7A.1** Identify products with inventory on hand (EndInv > 0) but zero sales in last 3 months of data
- [ ] **7A.2** Compute capital tied up in dead stock: `sum(onHand * unit_cost)`
- [ ] **7A.3** List top 20 dead stock items by value
- [ ] **7A.4** Recommendation: "~$X is tied up in dead stock. Recommend clearance sale, bundling, or discontinuation for [top items]"

#### Option B: Stockout Revenue Impact (RECOMMENDED — 45 min)

- [ ] **7B.1** Identify stockout events: periods where EndInv = 0 AND historical demand exists
- [ ] **7B.2** Estimate lost sales: `stockout_days * avg_daily_demand * avg_price`
- [ ] **7B.3** Sum lost revenue by product and overall
- [ ] **7B.4** Plot: **Top 10 products by lost revenue from stockouts**
- [ ] **7B.5** Recommendation: "Estimated $X in lost revenue from stockouts. Product [top item] alone accounts for $Y. Implementing ROP from Phase 6 would recover ~Z%"

#### Option C: Inventory Turnover Analysis (RECOMMENDED — 45 min)

- [ ] **7C.1** Compute inventory turnover ratio per product: `Annual Sales / Avg Inventory`
- [ ] **7C.2** Compute days of inventory on hand: `365 / turnover_ratio`
- [ ] **7C.3** Plot: **Turnover distribution** (histogram)
- [ ] **7C.4** Cross-reference with ABC: A-items should have higher turnover. Flag A-items with low turnover (concern) and C-items with very high turnover (possible reclassification)
- [ ] **7C.5** Recommendation: target turnover benchmarks per ABC class

#### Option D: Interactive Dashboard (IF TIME PERMITS — 1.5 hrs)

- [ ] **7D.1** Add `plotly` to requirements.txt
- [ ] **7D.2** Create an interactive notebook or simple Streamlit app with:
  - Dropdown to select product → shows sales trend, forecast, ROP, EOQ
  - ABC distribution (interactive treemap)
  - Vendor performance table (sortable)

---

### PHASE 8: POLISH & SUBMISSION [CORE]

**Estimated time: 1-1.5 hours**

#### 8A: Notebook Cleanup

- [ ] **8.1** Each notebook must have at the top:
  - Title (## heading)
  - Objective: 1-2 sentences on what this notebook does
  - Methodology: brief approach description
- [ ] **8.2** Each notebook must have at the bottom:
  - "Key Findings" section: 3-5 bullets
  - "Recommendations" section: 2-3 actionable bullets
- [ ] **8.3** Remove all debug cells, commented-out code, unused imports
- [ ] **8.4** Ensure all charts have: title, axis labels, legend (where applicable)
- [ ] **8.5** Run all notebooks top-to-bottom (Kernel → Restart & Run All) to verify they execute without errors

#### 8B: Executive Summary

- [ ] **8.6** Create `notebooks/00_executive_summary.ipynb` (or markdown section in README) with:
  - 3-paragraph business summary
  - Top 5 findings with dollar-value impact
  - Prioritized recommendations table:
    ```
    | Priority | Recommendation | Est. Annual Impact |
    |----------|---------------|--------------------|
    | 1        | Implement ROP for A-items | Prevent ~$X stockout losses |
    | 2        | Liquidate dead stock | Free ~$X in capital |
    | 3        | Switch to EOQ ordering | Save ~$X in ordering/holding |
    | 4        | JIT for [products] | Reduce holding by ~$X |
    | 5        | Consolidate to reliable vendors | Reduce lead time by X days |
    ```

#### 8C: README Finalization

- [ ] **8.7** Update README.md:
  - Executive summary (2-3 sentences)
  - Setup: Python version, `pip install -r requirements.txt`, data download instructions from Kaggle
  - How to run: `jupyter notebook`, then open notebooks in order (00 → 07)
  - Notebook index with 1-line description of each
  - Key findings (5 bullets)
  - Assumptions documented
- [ ] **8.8** Verify `.gitignore` excludes data/ and checkpoint files
- [ ] **8.9** Final `git add`, `git commit`, `git push`
- [ ] **8.10** Verify the GitHub repo is accessible and README renders correctly
- [ ] **8.11** Email submission to careers@slooze.xyz with repo link

---

## PART 5: CRITICAL MISTAKES TO AVOID

| # | Mistake | Why it's bad | How to avoid |
|---|---------|-------------|--------------|
| 1 | Global EOQ (one number for entire business) | Meaningless — different products need different order quantities | Always compute per-product or per-category |
| 2 | Random train/test split for time-series | Data leakage — future data leaks into training | Always use chronological split (last N weeks as test) |
| 3 | Forecasting sparse products with SARIMA | Model won't converge or will give garbage | Only forecast products with enough data points (>24 weeks of non-zero sales) |
| 4 | Not connecting analyses to each other | Looks like 5 separate homework problems | ABC feeds EOQ priority, lead time feeds ROP, forecast feeds both |
| 5 | Analysis without business interpretation | "MAPE is 12%" means nothing to a hiring manager | Always add: "This means X, so the business should do Y" |
| 6 | Ignoring the JIT requirement | It's explicitly in the task description | Must identify JIT-suitable products and compare to EOQ |
| 7 | Not handling data quality issues | Shows sloppiness | Document every cleaning decision |
| 8 | Over-engineering (Streamlit, Docker, CI/CD) before core is done | Evaluators want analysis quality, not DevOps | Finish all 6 core tasks with quality BEFORE any extras |
| 9 | Not specifying assumptions | Evaluator can't reproduce or validate | Every assumed parameter (S, H%, Z-score) must be stated and justified |
| 10 | Notebooks that don't run end-to-end | Instant disqualification for sloppiness | Restart kernel and run all before submitting |

---

## PART 6: FILES YOUR PLAN MENTIONS BUT NEVER USES

| File | What it contains | Where it should be used |
|------|-----------------|------------------------|
| `2017PurchasePricesDec.csv` | Unit purchase prices by Brand | Phase 5 (EOQ): unit cost for holding cost H. Phase 7 (Dead Stock): capital tied up. Phase 2 (ABC): could use cost-based classification |
| `BegInvFINAL.csv` | Starting inventory snapshot | Phase 1 (EDA): inventory profiling. Phase 1E: inventory equation check. Phase 7C: average inventory for turnover |
| `InvoicePurchases.csv` | Invoice-level purchase details | Phase 3 (Lead Time): may have additional date/vendor data. Phase 5 (EOQ): actual ordering cost estimation |

Make sure every file contributes to at least one analysis.

---

## PART 7: REVISED TIME BUDGET

| Phase | Task | Time | Status |
|-------|------|------|--------|
| 0 | Project Setup | 45 min | CORE |
| 1 | EDA (all sub-tasks) | 3 hrs | CORE |
| 2 | ABC Analysis | 1.5 hrs | CORE |
| 3 | Lead Time Analysis | 1.5 hrs | CORE |
| 4 | Demand Forecasting | 3.5 hrs | CORE |
| 5 | EOQ + JIT Analysis | 2 hrs | CORE |
| 6 | Reorder Point Analysis | 2 hrs | CORE |
| 7 | Bonus (pick 2-3) | 2 hrs | EXTRA |
| 8 | Polish & Submit | 1.5 hrs | CORE |
| **Total** | | **~18 hrs** | |

**Rule: Do not start Phase 7 until Phases 0-6 are complete and all notebooks run end-to-end.**
