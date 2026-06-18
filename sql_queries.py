"""
=============================================================================
  ApexPlanet Software Pvt. Ltd. — Task 2: EDA & Business Intelligence
  Script  : sql_queries.py
  Step    : 2 — SQL Business Questions via SQLite
  Author  : Data Analytics Intern
=============================================================================
"""

import os
import sqlite3
import pandas as pd

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "apexplanet_datasheet.xlsx")
DB_FILE   = os.path.join(BASE_DIR, "apexplanet.db")

# ═══════════════════════════════════════════════════════════════════════════════
# LOAD EXCEL → SQLITE
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 70)
print("  ApexPlanet SQL Analysis — Loading Excel → SQLite")
print("=" * 70)

df = pd.read_excel(DATA_FILE)
df.columns = df.columns.str.strip().str.replace(" ", "_").str.replace("-", "_")

# Parse dates
for col in df.columns:
    if "date" in col.lower() or "time" in col.lower():
        try:
            df[col] = pd.to_datetime(df[col])
            df[col] = df[col].dt.strftime("%Y-%m-%d")
        except Exception:
            pass

# Write to SQLite
conn = sqlite3.connect(DB_FILE)
df.to_sql("sales", conn, if_exists="replace", index=False)
print(f"\n✔  Written {len(df):,} rows to table 'sales' in {DB_FILE}")
print(f"   Columns: {df.columns.tolist()}\n")

# ── Helper ─────────────────────────────────────────────────────────────────────
def run_query(title, question, sql, note=""):
    print("─" * 70)
    print(f"  ❓  {title}")
    print(f"  Business Question: {question}")
    print(f"  SQL:\n")
    for line in sql.strip().splitlines():
        print(f"      {line}")
    result = pd.read_sql_query(sql, conn)
    print(f"\n  Result ({len(result)} row(s)):")
    print(result.to_string(index=False))
    if note:
        print(f"\n  📌  Insight: {note}")
    print()
    return result

# ─────────────────────────────────────────────────────────────────────────────
# Detect actual column names for adaptive queries
# ─────────────────────────────────────────────────────────────────────────────
cols = df.columns.str.lower().tolist()

def find_col(*candidates):
    """Return first matching column from df (case-insensitive)."""
    for c in candidates:
        for col in df.columns:
            if col.lower() == c.lower():
                return col
    return None

revenue_col  = find_col("revenue","sales","total_sales","amount","total_amount","sale_amount")
date_col     = find_col("date","order_date","sale_date","transaction_date","purchase_date")
category_col = find_col("category","product_category","cat","segment")
product_col  = find_col("product","product_name","item","item_name")
qty_col      = find_col("quantity","qty","units","units_sold")
region_col   = find_col("region","state","city","location","area")
customer_col = find_col("customer_id","customer","user_id","client_id")
mkt_col      = find_col("marketing_spend","marketing","ad_spend","advertising")
age_col      = find_col("age","customer_age")
gender_col   = find_col("gender","sex")
rating_col   = find_col("rating","score","review_score")

print(f"   Auto-detected key columns:")
print(f"     Revenue   : {revenue_col}")
print(f"     Date      : {date_col}")
print(f"     Category  : {category_col}")
print(f"     Product   : {product_col}")
print(f"     Quantity  : {qty_col}")
print(f"     Region    : {region_col}")
print(f"     Customer  : {customer_col}")
print(f"     Marketing : {mkt_col}")
print(f"     Age       : {age_col}")
print(f"     Gender    : {gender_col}")
print(f"     Rating    : {rating_col}\n")

# ─────────────────────────────────────────────────────────────────────────────
# BUILD & RUN QUERIES  (gracefully skips if column is not found)
# ─────────────────────────────────────────────────────────────────────────────
results = {}

# Q1 — Overall dataset overview
results["q1"] = run_query(
    "Q1 — Dataset Overview",
    "How many records exist and what is the overall revenue / quantity?",
    f"""
SELECT
    COUNT(*) AS Total_Records,
    {f'ROUND(SUM({revenue_col}), 2) AS Total_Revenue,' if revenue_col else ''}
    {f'ROUND(AVG({revenue_col}), 2) AS Avg_Revenue,'   if revenue_col else ''}
    {f'SUM({qty_col}) AS Total_Quantity,'               if qty_col     else ''}
    {f'COUNT(DISTINCT {customer_col}) AS Unique_Customers,' if customer_col else ''}
    {f'COUNT(DISTINCT {category_col}) AS Unique_Categories,' if category_col else ''}
    {f'COUNT(DISTINCT {product_col}) AS Unique_Products'     if product_col else '1 AS Placeholder'}
FROM sales
WHERE 1=1
    {f"AND {revenue_col} > 0" if revenue_col else ''}
""",
    "Gives a quick snapshot of dataset completeness and scale."
)

# Q2 — Top 5 products by revenue
if product_col and revenue_col:
    results["q2"] = run_query(
        "Q2 — Top 5 Products by Revenue",
        "Which 5 products generate the most revenue?",
        f"""
SELECT
    {product_col}      AS Product,
    COUNT(*)           AS Orders,
    ROUND(SUM({revenue_col}), 2) AS Total_Revenue,
    ROUND(AVG({revenue_col}), 2) AS Avg_Order_Value
FROM sales
WHERE {revenue_col} IS NOT NULL
  AND {revenue_col} > 0
GROUP BY {product_col}
ORDER BY Total_Revenue DESC
LIMIT 5
""",
        f"The top product drives the most sales — a key focus for inventory & marketing."
    )

# Q3 — Revenue by Category
if category_col and revenue_col:
    results["q3"] = run_query(
        "Q3 — Revenue & Orders by Category",
        "Which product category has the highest revenue and average order value?",
        f"""
SELECT
    {category_col}              AS Category,
    COUNT(*)                    AS Total_Orders,
    ROUND(SUM({revenue_col}), 2)  AS Total_Revenue,
    ROUND(AVG({revenue_col}), 2)  AS Avg_Order_Value,
    {f'ROUND(AVG({rating_col}), 2) AS Avg_Rating,' if rating_col else ''}
    ROUND(SUM({revenue_col}) * 100.0 / (SELECT SUM({revenue_col}) FROM sales WHERE {revenue_col} > 0), 2) AS Revenue_Share_Pct
FROM sales
WHERE {revenue_col} IS NOT NULL
  AND {revenue_col} > 0
GROUP BY {category_col}
ORDER BY Total_Revenue DESC
""",
        "Categories with high Avg_Order_Value are premium segments worth targeting."
    )

# Q4 — Monthly Revenue Trend
if date_col and revenue_col:
    results["q4"] = run_query(
        "Q4 — Monthly Revenue Trend",
        "What is the month-by-month sales / revenue trend?",
        f"""
SELECT
    SUBSTR({date_col}, 1, 7)      AS Year_Month,
    COUNT(*)                        AS Orders,
    ROUND(SUM({revenue_col}), 2)   AS Monthly_Revenue,
    ROUND(AVG({revenue_col}), 2)   AS Avg_Order_Value
FROM sales
WHERE {revenue_col} IS NOT NULL
  AND {revenue_col} > 0
  AND {date_col}  IS NOT NULL
GROUP BY Year_Month
ORDER BY Year_Month
""",
        "Seasonal spikes help plan promotions and stock levels."
    )

# Q5 — Regional performance
if region_col and revenue_col:
    results["q5"] = run_query(
        "Q5 — Revenue by Region",
        "Which region contributes the most to revenue?",
        f"""
SELECT
    {region_col}                    AS Region,
    COUNT(*)                        AS Orders,
    ROUND(SUM({revenue_col}), 2)   AS Total_Revenue,
    ROUND(AVG({revenue_col}), 2)   AS Avg_Revenue_Per_Order,
    {f'SUM({qty_col}) AS Units_Sold,' if qty_col else ''}
    ROUND(SUM({revenue_col}) * 100.0 / (SELECT SUM({revenue_col}) FROM sales WHERE {revenue_col} > 0), 2) AS Share_Pct
FROM sales
WHERE {revenue_col} IS NOT NULL
  AND {revenue_col} > 0
GROUP BY {region_col}
ORDER BY Total_Revenue DESC
""",
        "Under-performing regions are growth opportunities for targeted campaigns."
    )

# Q6 — Marketing Spend vs Revenue efficiency
if mkt_col and revenue_col:
    results["q6"] = run_query(
        "Q6 — Marketing ROI",
        "Which category/region delivers the best marketing spend ROI?",
        f"""
SELECT
    {category_col if category_col else "'All'"} AS Segment,
    ROUND(SUM({revenue_col}), 2)      AS Total_Revenue,
    ROUND(SUM({mkt_col}), 2)          AS Total_Mkt_Spend,
    ROUND(SUM({revenue_col}) / NULLIF(SUM({mkt_col}), 0), 2) AS ROI_Ratio
FROM sales
WHERE {revenue_col}  > 0
  AND {mkt_col}      > 0
{f'GROUP BY {category_col}' if category_col else ''}
ORDER BY ROI_Ratio DESC
""",
        "ROI_Ratio = Revenue / Marketing_Spend. Higher means better return."
    )

# Q7 — Customer demographics & spending
if gender_col and revenue_col:
    results["q7"] = run_query(
        "Q7 — Revenue by Gender",
        "How does spending differ across genders?",
        f"""
SELECT
    {gender_col}                    AS Gender,
    COUNT(*)                        AS Orders,
    ROUND(SUM({revenue_col}), 2)   AS Total_Revenue,
    ROUND(AVG({revenue_col}), 2)   AS Avg_Revenue,
    {f'ROUND(AVG({age_col}), 1) AS Avg_Age,' if age_col else ''}
    {f'ROUND(AVG({rating_col}), 2) AS Avg_Rating' if rating_col else '1 AS Placeholder'}
FROM sales
WHERE {gender_col}   IS NOT NULL
  AND {revenue_col}  > 0
GROUP BY {gender_col}
ORDER BY Total_Revenue DESC
""",
        "Helps tailor product recommendations and campaigns to each demographic."
    )

# Q8 — High value orders filter
if revenue_col:
    median_val = float(df[revenue_col].median()) if revenue_col in df.columns else 100
    results["q8"] = run_query(
        "Q8 — High-Value Orders (above median revenue)",
        f"How many orders are above the median revenue ({median_val:.0f}) and where are they from?",
        f"""
SELECT
    {category_col + ' AS Category,' if category_col else ''}
    {region_col   + ' AS Region,'   if region_col   else ''}
    COUNT(*)                         AS High_Value_Orders,
    ROUND(SUM({revenue_col}), 2)    AS HV_Revenue,
    ROUND(AVG({revenue_col}), 2)    AS HV_Avg_Revenue
FROM sales
WHERE {revenue_col} > {median_val:.2f}
{('GROUP BY ' + ', '.join(filter(None, [category_col, region_col]))) if (category_col or region_col) else ''}
ORDER BY HV_Revenue DESC
LIMIT 10
""",
        "High-value orders are the top 50%+ revenue drivers — prioritize retention."
    )

conn.close()

print("=" * 70)
print("  ✅  SQL ANALYSIS COMPLETE")
print(f"     SQLite database saved → {DB_FILE}")
print("=" * 70)
