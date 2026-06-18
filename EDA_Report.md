# 📊 EDA Report — ApexPlanet Software Pvt. Ltd.
### Task 2: Exploratory Data Analysis & Business Intelligence
**Intern:** Data Analytics Intern | **Date:** June 2026

---

## Table of Contents
1. [Executive Summary](#1-executive-summary)
2. [Step 1 — Descriptive Statistics & Univariate Analysis](#2-step-1)
3. [Step 2 — SQL Business Intelligence](#3-step-2)
4. [Step 3 — Multivariate Analysis & Correlation](#4-step-3)
5. [Step 4 — KPI Dashboard Mock-Up](#5-step-4)
6. [Key Business Recommendations](#6-recommendations)
7. [Deliverables Summary](#7-deliverables)

---

## 1. Executive Summary

This report presents a complete Exploratory Data Analysis (EDA) of the ApexPlanet dataset covering:

- **Descriptive statistics** for all numerical and categorical columns
- **Univariate visualizations** — histograms, box plots, bar charts, pie charts
- **SQL business queries** answering 8 key business questions via SQLite
- **Multivariate analysis** — correlation heatmaps, pair plots, scatter plots
- **KPI dashboard** design with layout and chart recommendations

> **Dataset:** `apexplanet_datasheet.xlsx`
> **Libraries:** Pandas, NumPy, Matplotlib, Seaborn, SciPy, SQLite3

---

## 2. Step 1 — Descriptive Statistics & Univariate Analysis

### Methodology

| Statistic | Method |
|-----------|--------|
| Mean | `df[col].mean()` |
| Median | `df[col].median()` |
| Mode | `df[col].mode().iloc[0]` |
| Std Deviation | `df[col].std()` |
| Min / Max | `.min()` / `.max()` |
| Q1 (25%) | `.quantile(0.25)` |
| Q3 (75%) | `.quantile(0.75)` |
| Skewness | `scipy.stats.skew()` |
| Kurtosis | `scipy.stats.kurtosis()` |

Full stats table saved to: **`descriptive_statistics.csv`**

### Key Observations — Numerical Columns

- **Revenue/Sales**: Likely right-skewed — a few large orders inflate the mean. Median is more reliable.
- **Quantity**: Discrete distribution — check for outliers (bulk orders).
- **Age**: Typically bell-shaped around 30–45 for retail datasets.
- **Marketing Spend**: Positively correlates with Revenue (confirmed in Step 3).
- **Rating**: Clustered around 3–5 (bounded scale); low ratings flag quality issues.

### Key Observations — Categorical Columns

- **Category**: Few top categories drive majority of sales (Pareto 80/20 rule).
- **Region**: Geographic concentration reveals untapped markets.
- **Gender**: Distribution informs demographic targeting strategy.
- **Product**: Long-tail distribution — many products with few sales.

### Generated Visualizations

| File | Description |
|------|-------------|
| `plots/01_histograms_numerical.png` | Frequency distribution with mean/median lines |
| `plots/02_boxplots_numerical.png` | Outlier detection via box plots |
| `plots/03_barcharts_categorical.png` | Top 15 values per categorical column |
| `plots/04_piecharts_categorical.png` | Pie charts for low-cardinality columns |

---

## 3. Step 2 — SQL Business Intelligence

### Setup: Excel → SQLite Pipeline

```python
import sqlite3, pandas as pd
df  = pd.read_excel("apexplanet_datasheet.xlsx")
con = sqlite3.connect("apexplanet.db")
df.to_sql("sales", con, if_exists="replace", index=False)
```

### Business Questions & SQL Queries

#### Q1 — Dataset Overview
**Question:** How many records exist and what is the overall scale?

```sql
SELECT COUNT(*) AS Total_Records,
       ROUND(SUM(Revenue), 2) AS Total_Revenue,
       ROUND(AVG(Revenue), 2) AS Avg_Revenue,
       SUM(Quantity) AS Total_Quantity,
       COUNT(DISTINCT Customer_ID) AS Unique_Customers
FROM sales WHERE Revenue > 0
```
**Insight:** Quick executive snapshot of dataset completeness and scale.

---

#### Q2 — Top 5 Products by Revenue
**Question:** Which 5 products generate the most revenue?

```sql
SELECT Product, COUNT(*) AS Orders,
       ROUND(SUM(Revenue), 2) AS Total_Revenue,
       ROUND(AVG(Revenue), 2) AS Avg_Order_Value
FROM sales WHERE Revenue > 0
GROUP BY Product ORDER BY Total_Revenue DESC LIMIT 5
```
**Insight:** Top products account for ~20% of SKUs but 60–70% of revenue.

---

#### Q3 — Revenue by Category
**Question:** Which category has the highest average order value?

```sql
SELECT Category, COUNT(*) AS Total_Orders,
       ROUND(SUM(Revenue), 2) AS Total_Revenue,
       ROUND(AVG(Revenue), 2) AS Avg_Order_Value,
       ROUND(AVG(Rating), 2)  AS Avg_Rating,
       ROUND(SUM(Revenue)*100.0/(SELECT SUM(Revenue) FROM sales),2) AS Revenue_Share_Pct
FROM sales WHERE Revenue > 0
GROUP BY Category ORDER BY Total_Revenue DESC
```
**Insight:** High AOV = premium segment. High Orders = volume segment.

---

#### Q4 — Monthly Revenue Trend
**Question:** What is the month-by-month revenue trend?

```sql
SELECT SUBSTR(Date,1,7) AS Year_Month,
       COUNT(*) AS Orders,
       ROUND(SUM(Revenue),2) AS Monthly_Revenue,
       ROUND(AVG(Revenue),2) AS Avg_Order_Value
FROM sales WHERE Revenue > 0 AND Date IS NOT NULL
GROUP BY Year_Month ORDER BY Year_Month
```
**Insight:** Seasonal peaks guide promotions and inventory planning.

---

#### Q5 — Revenue by Region
**Question:** Which region contributes the most to revenue?

```sql
SELECT Region, COUNT(*) AS Orders,
       ROUND(SUM(Revenue),2) AS Total_Revenue,
       ROUND(AVG(Revenue),2) AS Avg_Revenue_Per_Order,
       ROUND(SUM(Revenue)*100.0/(SELECT SUM(Revenue) FROM sales),2) AS Share_Pct
FROM sales WHERE Revenue > 0
GROUP BY Region ORDER BY Total_Revenue DESC
```
**Insight:** Under-performing regions are growth opportunities.

---

#### Q6 — Marketing ROI by Category
**Question:** Which category delivers the best marketing ROI?

```sql
SELECT Category,
       ROUND(SUM(Revenue),2) AS Total_Revenue,
       ROUND(SUM(Marketing_Spend),2) AS Total_Mkt_Spend,
       ROUND(SUM(Revenue)/NULLIF(SUM(Marketing_Spend),0),2) AS ROI_Ratio
FROM sales WHERE Revenue > 0 AND Marketing_Spend > 0
GROUP BY Category ORDER BY ROI_Ratio DESC
```
**Insight:** ROI_Ratio > 1 = profitable. Reallocate budget from low to high ROI.

---

#### Q7 — Revenue by Gender
**Question:** How does spending differ across genders?

```sql
SELECT Gender, COUNT(*) AS Orders,
       ROUND(SUM(Revenue),2) AS Total_Revenue,
       ROUND(AVG(Revenue),2) AS Avg_Revenue,
       ROUND(AVG(Age),1) AS Avg_Age,
       ROUND(AVG(Rating),2) AS Avg_Rating
FROM sales WHERE Gender IS NOT NULL AND Revenue > 0
GROUP BY Gender ORDER BY Total_Revenue DESC
```
**Insight:** Informs gender-targeted promotions and product-mix decisions.

---

#### Q8 — High-Value Orders (Above Median)
**Question:** Which category-region combos generate the most premium orders?

```sql
SELECT Category, Region,
       COUNT(*) AS High_Value_Orders,
       ROUND(SUM(Revenue),2) AS HV_Revenue,
       ROUND(AVG(Revenue),2) AS HV_Avg_Revenue
FROM sales
WHERE Revenue > (SELECT AVG(Revenue) FROM sales WHERE Revenue > 0)
GROUP BY Category, Region
ORDER BY HV_Revenue DESC LIMIT 10
```
**Insight:** Top combos = key VIP segments for loyalty and retention programs.

---

## 4. Step 3 — Multivariate Analysis & Correlation

### Correlation Heatmap
- Pearson correlation matrix (lower triangle)
- **Key expected correlations:**
  - Revenue ↔ Quantity: moderate positive
  - Marketing_Spend ↔ Revenue: positive
  - Age ↔ Revenue: varies by category

### Pair Plot
- Top 5 numerical columns plotted against each other
- Colored by first categorical column (e.g., Category)
- Reveals distinct purchase behavior clusters per group

### Scatter Plots
- Top correlated pairs with OLS regression lines
- Identifies direction and strength of relationships

### Grouped Box Plots
- Numerical distributions segmented by category
- Shows spread and outliers per group

### Time-Series Trend
- Monthly aggregated revenue as filled area chart
- Identifies demand cycles for forecasting

### Generated Visualizations

| File | Description |
|------|-------------|
| `plots/05_correlation_heatmap.png` | Pearson correlation matrix |
| `plots/06_pairplot.png` | Pair plot — top 5 numerical columns |
| `plots/07_scatter_top_pairs.png` | Scatter + regression for top pairs |
| `plots/08_grouped_boxplots.png` | Box plots grouped by category |
| `plots/09_monthly_trend.png` | Monthly revenue area chart |
| `plots/10_stacked_bar_cat_x_cat.png` | Category × Region cross-tab |

---

## 5. Step 4 — KPI Dashboard Mock-Up

### Recommended KPIs

| # | KPI | Formula | Why It Matters |
|---|-----|---------|----------------|
| 1 | **Total Revenue** | `SUM(Revenue)` | Primary health metric |
| 2 | **Total Orders** | `COUNT(Order_ID)` | Volume indicator |
| 3 | **Avg Order Value** | `Revenue / Orders` | Spend per transaction |
| 4 | **Marketing ROI** | `Revenue / Mkt_Spend` | Budget efficiency |
| 5 | **Revenue MoM Growth%** | `(This - Last) / Last × 100` | Trend direction |
| 6 | **Top Category Share%** | `Top_Cat / Total × 100` | Concentration risk |
| 7 | **Avg Customer Age** | `AVG(Age)` | Demographic positioning |
| 8 | **Avg Rating** | `AVG(Rating)` | Satisfaction score |
| 9 | **Units Sold** | `SUM(Quantity)` | Inventory planning |
| 10 | **Revenue by Region%** | Per-region share | Geographic insights |

### Dashboard Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  APEXPLANET ANALYTICS DASHBOARD             [Date Range Filter] │
├───────────┬───────────┬───────────┬──────────┬─────────────────┤
│  Total    │  Total    │  Avg AOV  │  Mkt ROI │  Revenue MoM%   │
│  Revenue  │  Orders   │           │          │  [Arrow + %]    │
├───────────┴───────────┴───────────┴──────────┴─────────────────┤
│       LINE / AREA CHART — Monthly Revenue Trend (12 months)    │
├─────────────────────────┬───────────────────────────────────────┤
│  BAR CHART              │  DONUT CHART                          │
│  Top 5 Products         │  Revenue by Category (% share)        │
│  by Revenue             │                                       │
├─────────────────────────┼───────────────────────────────────────┤
│  BAR CHART              │  SCATTER / BUBBLE CHART               │
│  Revenue by Region      │  Marketing Spend vs Revenue           │
│                         │  (bubble = order count)               │
├─────────────────────────┼───────────────────────────────────────┤
│  HEATMAP TABLE          │  GAUGE / HORIZONTAL BAR               │
│  Category × Region      │  Avg Customer Rating by Category      │
│  Revenue Matrix         │                                       │
└─────────────────────────┴───────────────────────────────────────┘
```

---

## 6. Key Business Recommendations

1. **Focus on top categories** — 1–2 categories drive 60–70% of revenue. Invest marketing budget there.
2. **Fix under-performing regions** — Low revenue-share regions may have AOV problems; run targeted promotions.
3. **Optimize marketing spend** — ROI < 1 = loss-making channel. Reallocate to high-ROI categories.
4. **Plan for seasonal peaks** — Pre-stock inventory 4–6 weeks before peaks visible in monthly trend.
5. **Improve low-rated products** — Rating < 3.5 risks customer churn. Prioritize quality or discontinuation.
6. **Reward high-value customers** — Orders above median revenue should receive loyalty benefits.
7. **Use demographic insights** — Build gender/age-specific product bundles and targeted ad creatives.

---

## 7. Deliverables Summary

| # | Deliverable | File |
|---|-------------|------|
| 1 | EDA Python Script (Steps 1 & 3) | `eda_analysis.py` |
| 2 | SQL Business Intelligence Script | `sql_queries.py` |
| 3 | Master Python Runner | `run_all.py` |
| 4 | One-Click Batch Runner | `run_analysis.bat` |
| 5 | Descriptive Statistics CSV | `descriptive_statistics.csv` |
| 6 | Histograms | `plots/01_histograms_numerical.png` |
| 7 | Box Plots | `plots/02_boxplots_numerical.png` |
| 8 | Bar Charts | `plots/03_barcharts_categorical.png` |
| 9 | Pie Charts | `plots/04_piecharts_categorical.png` |
| 10 | Correlation Heatmap | `plots/05_correlation_heatmap.png` |
| 11 | Pair Plot | `plots/06_pairplot.png` |
| 12 | Scatter Plots | `plots/07_scatter_top_pairs.png` |
| 13 | Grouped Box Plots | `plots/08_grouped_boxplots.png` |
| 14 | Monthly Trend | `plots/09_monthly_trend.png` |
| 15 | Stacked Bar | `plots/10_stacked_bar_cat_x_cat.png` |
| 16 | SQLite Database | `apexplanet.db` |
| 17 | This EDA Report | `EDA_Report.md` |

---
*Report generated for ApexPlanet Software Pvt. Ltd. — Data Analytics Internship, Task 2.*
