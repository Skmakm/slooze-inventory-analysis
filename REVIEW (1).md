# Remaining Fixes & Improvements

---

## GROUP 1: SUBMISSION BLOCKERS (Fix before git push)

These will cause the submission to fail or look broken to evaluators.

### 1.1 `.gitignore` blocks notebooks and outputs

**Impact: Evaluators will see an empty repo with no notebooks and no charts.**

Current `.gitignore` has two destructive lines:
- Line 6: `.ipynb` — blocks ALL Jupyter notebooks from being committed
- Line 7: `outputs/` — blocks all generated PNGs and CSVs from being committed

**Fix:** Replace entire `.gitignore` with:
```
data/*.csv
__pycache__/
.ipynb_checkpoints/
*.pyc
.env
.DS_Store
```

**Time: 2 min**

---

## GROUP 2: DATA QUALITY & CORRECTNESS

Issues that affect the accuracy of analysis or evaluator trust.

### 2.1 EDA findings are hardcoded templates — not data-driven

**Impact: Evaluator reads generic filler text instead of actual numbers. Looks lazy — especially next to notebooks 02-06 which already have real figures.**

Every "Key Findings" markdown cell in `01_eda.ipynb` uses generic language with zero actual numbers:

| Cell | Current text (generic) | Should say (data-driven) |
|------|----------------------|--------------------------|
| 24 | "The monthly revenue trend shows seasonal patterns with peaks during holiday seasons" | "Monthly revenue ranges from $X to $Y, with a peak in [month] and a trough in [month]. Revenue [grew/declined] X% over the period" |
| 27 | "Top 20 products represent a significant portion of total revenue" | "Top 20 products account for X% of total revenue ($Y). #1 is Capt Morgan Spiced Rum at $444.8K" |
| 30 | "High-volume products may differ from high-revenue products" | "X of the top 20 by volume also appear in the top 20 by revenue. [Product] is high-volume but low-revenue (potential traffic driver)" |
| 33 | "Significant revenue variation across stores indicates different store sizes/locations" | "Revenue per store ranges from $X to $Y. Top store generates Xx more than the bottom store" |
| 36 | "Weekend sales (Friday-Sunday) typically higher for wine & spirits retail" | "[Day] is the highest sales day ($X avg), [Day] is the lowest ($Y avg). Weekend accounts for X% of weekly revenue" |
| 39 | "Clear seasonal peaks likely around holidays" | "[Month] has the highest avg sales ($X), [Month] the lowest ($Y). Seasonal spread is X%" |
| 44 | "Purchase patterns should ideally track with sales demand" | "Purchases [lag/lead] sales by approximately X weeks. Monthly purchase volume is $X vs sales of $Y" |
| 47 | "Vendor concentration helps assess supply chain risk" | "Top 5 vendors account for X% of total purchase dollars. [Vendor] is the largest at $Y" |
| 52 | "Many products may have zero or low inventory" | "X products have zero ending inventory. Median on-hand is X units. Distribution is heavily right-skewed (top 1% hold X% of total inventory)" |
| 57 | "Stockout products represent lost revenue opportunity" | "X products had zero ending inventory AND recorded sales. These products generated $Y in revenue — direct stockout risk" |
| 60 | "High turnover products should be prioritized" | "Median turnover ratio is X. Top 5 fastest-turning products: [list]. X products have turnover < 1 (holding > 1 year of supply)" |
| 70 | Entire cell is hardcoded template text | Replace with computed summary pulling actual numbers from the analysis above |

**How to fix:** Each markdown cell should reference numbers computed in the code cell directly above it. The code cells already print the right numbers — the markdown just never picks them up.

**Time: 45-60 min**

### 2.2 Demand forecasting calls the model "SARIMA" but it's actually ARIMA

In `03_demand_forecasting.ipynb` cell 13:
```python
sarima_model = SARIMAX(train['Revenue'], order=(1,1,0), seasonal_order=(0,0,0,0), ...)
```

With all seasonal terms at `(0,0,0,0)`, this is ARIMA(1,1,0), not SARIMA. The "S" adds nothing. This is a data limitation (only 9 weeks — too short for seasonal modeling), not a code bug. But calling it SARIMA when there are zero seasonal terms will lose credibility with an evaluator who knows time-series.

**Fix:** Rename to "ARIMA(1,1,0)" everywhere in the notebook. Add a note: "Seasonal ARIMA requires 2+ full seasonal cycles (104+ weeks). With only 9 weeks of data, we use non-seasonal ARIMA."

**Time: 5 min**

### 2.3 Safety stock CV fallback of 0.3 is arbitrary

In `06_reorder_point.ipynb` cell 3:
```python
daily_demand['Std_Daily_Demand'] = daily_demand['Avg_Daily_Demand'] * 0.3
```

A CV of 0.3 is hardcoded as fallback for products with missing demand variability data. Wine/spirits retail typically has CV 0.4-0.8. This underestimates safety stock, leading to more stockouts than intended.

**Fix:** Compute actual median CV from products that DO have enough data, then use that as the fallback:
```python
known_cv = daily_demand_stats['Std_Daily_Demand_Actual'] / daily_demand['Avg_Daily_Demand']
fallback_cv = known_cv.median()  # data-driven, not 0.3
daily_demand['Std_Daily_Demand'] = daily_demand['Avg_Daily_Demand'] * fallback_cv
```

**Time: 5 min**

---

## GROUP 3: PERFORMANCE & MEMORY

These slow down notebook execution and waste memory. Important if evaluators run the notebooks locally.

### 3.1 Every notebook loads ALL 6 CSVs (~570MB) even when it only needs 1-2

`load_all_data()` reads all 6 files every time. PurchasesFINAL alone is 400MB.

| Notebook | Files actually needed | Wasted memory |
|----------|----------------------|---------------|
| 02_abc | Sales + EndInv + Prices | ~420MB wasted (Purchases + Invoice + BegInv loaded unnecessarily) |
| 03_forecast | Sales only | ~440MB wasted |
| 04_lead_time | Purchases + Invoice | ~170MB wasted |
| 05_eoq | Purchases + Invoice + Prices | ~170MB wasted (but also reads from outputs/) |
| 06_rop | Sales + EndInv | ~420MB wasted |

**Fix:** Add selective loading to `data_loader.py`:
```python
def load_data(*names, data_dir=DATA_DIR):
    """Load specific files: load_data('SalesFINAL12312016', 'EndInvFINAL12312016')"""
    dataframes = {}
    for name in names:
        csv_file = name if name.endswith('.csv') else name + '.csv'
        file_path = Path(data_dir) / csv_file
        df = pd.read_csv(file_path)
        date_cols = DATE_COLUMNS.get(csv_file, [])
        for col in date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        dataframes[csv_file.replace('.csv', '')] = df
    return dataframes
```

Then update each notebook to load only what it needs. Keep `load_all_data()` working for backward compatibility.

**Time: 15 min**

### 3.2 Nested groupby-apply in ROP notebook is extremely slow

In `06_reorder_point.ipynb` cell 3:
```python
daily_demand_stats = sales.groupby(['Brand']).apply(
    lambda x: x.groupby(x['SalesDate'].dt.date)['SalesQuantity'].sum().std()
)
```

This runs a nested groupby inside `.apply()` on 1M+ rows. It creates a temporary DataFrame for every Brand, then groups again by date inside each one.

**Fix:** Vectorized two-step groupby (10-50x faster):
```python
daily_totals = sales.groupby(['Brand', sales['SalesDate'].dt.date])['SalesQuantity'].sum()
daily_demand_stats = daily_totals.groupby('Brand').std().reset_index(name='Std_Daily_Demand_Actual')
```

**Time: 5 min**

### 3.3 Large CSV dtype optimization

PurchasesFINAL (400MB, 2.37M rows) uses default float64/object dtypes. Specifying smaller types cuts memory 40-60%.

**Fix:** Add dtype hints to `data_loader.py` for large files:
```python
DTYPE_OVERRIDES = {
    'PurchasesFINAL12312016.csv': {
        'Store': 'int16', 'Brand': 'int16', 'VendorNumber': 'int16',
        'Quantity': 'int32', 'PurchasePrice': 'float32', 'Dollars': 'float32'
    },
    'SalesFINAL12312016.csv': {
        'Store': 'int16', 'Brand': 'int16', 'VendorNo': 'int16',
        'SalesQuantity': 'int32', 'SalesPrice': 'float32', 'SalesDollars': 'float32'
    }
}
```

**Time: 10 min**

### 3.4 ABC `.apply()` can be vectorized

In `02_abc_analysis.ipynb` cell 5:
```python
product_revenue['ABC_Class'] = product_revenue['Cumulative_Pct'].apply(classify_abc)
```

Row-by-row `.apply()` on 7,658 products. Small data so low impact, but trivial to vectorize:

**Fix:**
```python
product_revenue['ABC_Class'] = np.select(
    [product_revenue['Cumulative_Pct'] <= 70, product_revenue['Cumulative_Pct'] <= 90],
    ['A', 'B'], default='C'
)
```

**Time: 2 min**

---

## GROUP 4: MISSING ANALYSIS (Differentiators)

Not blocking submission, but the gap between "complete" and "impressive."

### 4.1 No bonus insights notebook (07_bonus_insights.ipynb)

The requirement says:
> "Any other aspects/analysis/trends that you can bring to the table."

This is where "creativity" and "depth" get scored. All 5 core tasks are done — this is the remaining gap.

**Recommended contents (pick 2-3):**

#### A. Dead Stock Analysis (45 min)
- Filter EndInvFINAL: products with `onHand > 0` but zero sales in the last 30 days of sales data
- Compute capital tied up: `sum(onHand * Price)`
- List top 20 dead stock items by value
- Recommendation: "~$X tied up in dead stock. Recommend clearance/bundling for [top items]"

#### B. Stockout Revenue Impact (45 min)
- Identify products where EndInv `onHand = 0` AND the product has historical sales
- Estimate lost daily revenue: `avg_daily_demand * avg_price`
- Estimate lost revenue over the stockout period
- Plot: top 10 products by lost revenue
- Recommendation: "Estimated $X in lost revenue. Implementing ROP from notebook 06 would prevent Y% of these"

#### C. Inventory Turnover by ABC Class (30 min)
- Compute: `Annualized Sales Qty / Avg Inventory` per product
- Cross-reference with ABC class — A-items should turn faster
- Flag anomalies: A-items with low turnover (concern), C-items with high turnover (possible reclassification)
- Recommendation: target turnover benchmarks per class

### 4.2 ABC-XYZ overlay

Combine revenue-based ABC with demand variability (CV) based XYZ classification. Creates a 3x3 matrix (AX, AY, AZ, BX...) for nuanced inventory strategy. Impressive but not required.

### 4.3 Interactive Plotly charts

Would elevate the presentation. Not expected.

---

## SUMMARY TABLE

| # | Item | Group | Severity | Est. Time |
|---|------|-------|----------|-----------|
| 1.1 | Fix `.gitignore` | Submission Blocker | **CRITICAL** | 2 min |
| 2.1 | Replace EDA hardcoded findings with real numbers | Data Quality | **HIGH** | 45-60 min |
| 2.2 | Rename SARIMA to ARIMA (honesty about model) | Data Quality | **MEDIUM** | 5 min |
| 2.3 | Data-driven CV fallback for safety stock | Data Quality | **MEDIUM** | 5 min |
| 3.1 | Selective data loading per notebook | Performance | **MEDIUM** | 15 min |
| 3.2 | Vectorize ROP daily demand std calculation | Performance | **MEDIUM** | 5 min |
| 3.3 | Dtype optimization for large CSVs | Performance | **LOW** | 10 min |
| 3.4 | Vectorize ABC `.apply()` | Performance | **LOW** | 2 min |
| 4.1 | Create `07_bonus_insights.ipynb` | Missing Analysis | **MEDIUM** | 1-1.5 hrs |
| 4.2 | ABC-XYZ overlay | Missing Analysis | **LOW** | 45 min |
| 4.3 | Interactive Plotly charts | Missing Analysis | **LOW** | 1 hr |

---

## RECOMMENDED EXECUTION ORDER

**Phase A — Critical path (do first, ~1 hour):**
1. Fix `.gitignore` (1.1) — 2 min
2. Rename SARIMA to ARIMA (2.2) — 5 min
3. Fix CV fallback (2.3) — 5 min
4. Replace EDA hardcoded findings (2.1) — 45-60 min

**Phase B — Performance (do second, ~30 min):**
5. Add selective loading to `data_loader.py` (3.1) — 15 min
6. Vectorize ROP groupby (3.2) — 5 min
7. Dtype optimization (3.3) — 10 min
8. Vectorize ABC apply (3.4) — 2 min

**Phase C — Differentiators (do if time permits, ~1.5 hrs):**
9. Create bonus insights notebook (4.1) — 1-1.5 hrs
10. ABC-XYZ overlay (4.2) — 45 min
11. Plotly charts (4.3) — 1 hr

**Minimum work for a solid submission: Phase A (~1 hour)**
**Full polish: Phase A + B + C item 9 (~3 hours)**
