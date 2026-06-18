"""
=============================================================================
  ApexPlanet Software Pvt. Ltd. — Task 2: EDA & Business Intelligence
  Script  : eda_analysis.py
  Steps   : 1 (Descriptive Statistics & Univariate Analysis)
            3 (Multivariate Analysis & Correlation)
  Author  : Data Analytics Intern
=============================================================================
"""

import os
import warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # non-interactive backend — safe for saving files
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats

warnings.filterwarnings("ignore")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_FILE  = os.path.join(BASE_DIR, "apexplanet_datasheet.xlsx")
PLOTS_DIR  = os.path.join(BASE_DIR, "plots")
os.makedirs(PLOTS_DIR, exist_ok=True)

# ── Global style ─────────────────────────────────────────────────────────────
PALETTE    = "husl"
BG         = "#0f172a"
FG         = "#e2e8f0"
ACCENT     = "#38bdf8"
ACCENT2    = "#818cf8"
GRID_CLR   = "#1e293b"

def apply_dark_style():
    plt.rcParams.update({
        "figure.facecolor"  : BG,
        "axes.facecolor"    : GRID_CLR,
        "axes.edgecolor"    : "#334155",
        "axes.labelcolor"   : FG,
        "axes.titlecolor"   : FG,
        "axes.titlesize"    : 13,
        "axes.labelsize"    : 11,
        "xtick.color"       : FG,
        "ytick.color"       : FG,
        "text.color"        : FG,
        "grid.color"        : "#334155",
        "grid.linestyle"    : "--",
        "grid.alpha"        : 0.5,
        "legend.facecolor"  : "#1e293b",
        "legend.edgecolor"  : "#334155",
        "font.family"       : "DejaVu Sans",
        "savefig.dpi"       : 150,
        "savefig.bbox"      : "tight",
        "savefig.facecolor" : BG,
    })

apply_dark_style()

# ═══════════════════════════════════════════════════════════════════════════════
# 1. LOAD DATA
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 70)
print("  ApexPlanet EDA — Loading Data")
print("=" * 70)

df = pd.read_excel(DATA_FILE)

# Normalize column names
df.columns = df.columns.str.strip().str.replace(" ", "_").str.replace("-", "_")

print(f"\n✔  Loaded  : {DATA_FILE}")
print(f"   Shape   : {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"\n   Columns : {df.columns.tolist()}\n")

# Auto-detect column types
num_cols  = df.select_dtypes(include=[np.number]).columns.tolist()
cat_cols  = df.select_dtypes(include=["object", "category"]).columns.tolist()
date_cols = df.select_dtypes(include=["datetime64"]).columns.tolist()

# Try to parse date-like object columns
for col in cat_cols.copy():
    try:
        converted = pd.to_datetime(df[col], infer_datetime_format=True)
        df[col]   = converted
        cat_cols.remove(col)
        date_cols.append(col)
    except Exception:
        pass

print(f"   Numerical columns  ({len(num_cols)}) : {num_cols}")
print(f"   Categorical columns({len(cat_cols)}) : {cat_cols}")
print(f"   Date columns       ({len(date_cols)}) : {date_cols}")

# ═══════════════════════════════════════════════════════════════════════════════
# 2. BASIC DATA QUALITY CHECK
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "─" * 70)
print("  DATA QUALITY")
print("─" * 70)
missing = df.isnull().sum()
missing_pct = (missing / len(df) * 100).round(2)
quality_df = pd.DataFrame({"Missing_Count": missing, "Missing_%": missing_pct,
                            "Dtype": df.dtypes})
quality_df = quality_df[quality_df["Missing_Count"] > 0].sort_values("Missing_%", ascending=False)
if quality_df.empty:
    print("✔  No missing values found.\n")
else:
    print(quality_df.to_string())
    print()

duplicates = df.duplicated().sum()
print(f"   Duplicate rows : {duplicates:,}")

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 1 — DESCRIPTIVE STATISTICS
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("  STEP 1 — DESCRIPTIVE STATISTICS")
print("=" * 70)

# ── 1A. Numerical Summary ─────────────────────────────────────────────────────
print("\n[1A] Numerical Summary Statistics\n")
if num_cols:
    summary_rows = []
    for col in num_cols:
        s = df[col].dropna()
        mode_val = s.mode()
        summary_rows.append({
            "Column"     : col,
            "Count"      : int(s.count()),
            "Mean"       : round(s.mean(), 3),
            "Median"     : round(s.median(), 3),
            "Mode"       : round(mode_val.iloc[0], 3) if not mode_val.empty else "N/A",
            "Std Dev"    : round(s.std(), 3),
            "Min"        : round(s.min(), 3),
            "Q1 (25%)"   : round(s.quantile(0.25), 3),
            "Q3 (75%)"   : round(s.quantile(0.75), 3),
            "Max"        : round(s.max(), 3),
            "Skewness"   : round(stats.skew(s), 3),
            "Kurtosis"   : round(stats.kurtosis(s), 3),
        })
    stats_df = pd.DataFrame(summary_rows).set_index("Column")
    print(stats_df.to_string())
    stats_df.to_csv(os.path.join(BASE_DIR, "descriptive_statistics.csv"))
    print("\n   ✔  Saved → descriptive_statistics.csv")

# ── 1B. Categorical Frequency Distribution ────────────────────────────────────
print("\n[1B] Categorical Frequency Distribution\n")
for col in cat_cols:
    vc = df[col].value_counts()
    pct = (vc / len(df) * 100).round(2)
    freq_df = pd.DataFrame({"Count": vc, "Percentage": pct})
    print(f"  ▸  {col}  (unique: {df[col].nunique()})")
    print(freq_df.to_string())
    print()

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 1 — UNIVARIATE VISUALIZATIONS
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("  STEP 1 — UNIVARIATE VISUALIZATIONS")
print("=" * 70)

# ── Histograms for numerical columns ─────────────────────────────────────────
if num_cols:
    n   = len(num_cols)
    cols_per_row = 3
    rows = (n + cols_per_row - 1) // cols_per_row
    fig, axes = plt.subplots(rows, cols_per_row,
                              figsize=(cols_per_row * 5, rows * 4))
    fig.suptitle("ApexPlanet — Histograms (Numerical Columns)",
                 fontsize=16, color=FG, fontweight="bold", y=1.01)
    axes = axes.flatten() if n > 1 else [axes]
    cmap = plt.cm.get_cmap("cool", n)

    for i, col in enumerate(num_cols):
        ax = axes[i]
        data = df[col].dropna()
        ax.hist(data, bins=30, color=cmap(i), edgecolor="white",
                linewidth=0.4, alpha=0.85)
        ax.axvline(data.mean(),   color="#f97316", linewidth=1.8,
                   linestyle="--", label=f"Mean: {data.mean():.2f}")
        ax.axvline(data.median(), color="#a3e635", linewidth=1.8,
                   linestyle=":",  label=f"Median: {data.median():.2f}")
        ax.set_title(col)
        ax.set_xlabel(col)
        ax.set_ylabel("Frequency")
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)

    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)

    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "01_histograms_numerical.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/01_histograms_numerical.png")

# ── Box plots for numerical columns ──────────────────────────────────────────
if num_cols:
    fig, axes = plt.subplots(rows, cols_per_row,
                              figsize=(cols_per_row * 5, rows * 4))
    fig.suptitle("ApexPlanet — Box Plots (Numerical Columns)",
                 fontsize=16, color=FG, fontweight="bold", y=1.01)
    axes = axes.flatten() if n > 1 else [axes]
    for i, col in enumerate(num_cols):
        ax = axes[i]
        bp = ax.boxplot(df[col].dropna(), patch_artist=True, notch=True,
                        medianprops=dict(color="#f97316", linewidth=2))
        bp["boxes"][0].set_facecolor(cmap(i))
        bp["boxes"][0].set_alpha(0.7)
        ax.set_title(col)
        ax.set_ylabel(col)
        ax.grid(True, alpha=0.3)
    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)
    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "02_boxplots_numerical.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/02_boxplots_numerical.png")

# ── Bar charts for categorical columns ───────────────────────────────────────
if cat_cols:
    n2 = len(cat_cols)
    rows2 = (n2 + 1) // 2
    fig, axes = plt.subplots(rows2, 2, figsize=(14, rows2 * 5))
    fig.suptitle("ApexPlanet — Bar Charts (Categorical Columns)",
                 fontsize=16, color=FG, fontweight="bold", y=1.01)
    axes = axes.flatten() if n2 > 1 else [axes]
    bar_cmap = plt.cm.get_cmap("plasma", 12)

    for i, col in enumerate(cat_cols):
        ax = axes[i]
        vc = df[col].value_counts().head(15)
        colors = [bar_cmap(j / len(vc)) for j in range(len(vc))]
        bars = ax.barh(vc.index.astype(str), vc.values, color=colors,
                       edgecolor="white", linewidth=0.3)
        for bar, val in zip(bars, vc.values):
            ax.text(bar.get_width() + 0.01 * vc.max(), bar.get_y() + bar.get_height() / 2,
                    f"{val:,}", va="center", ha="left", fontsize=8, color=FG)
        ax.set_title(f"{col}  (top {min(15, df[col].nunique())})")
        ax.set_xlabel("Count")
        ax.grid(True, axis="x", alpha=0.3)
        ax.invert_yaxis()

    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)

    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "03_barcharts_categorical.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/03_barcharts_categorical.png")

# ── Pie charts for low-cardinality categorical columns ────────────────────────
low_card = [c for c in cat_cols if df[c].nunique() <= 8]
if low_card:
    n3 = len(low_card)
    fig, axes = plt.subplots(1, n3, figsize=(n3 * 5, 5))
    fig.suptitle("ApexPlanet — Pie Charts (Low-Cardinality Columns)",
                 fontsize=16, color=FG, fontweight="bold")
    axes = axes.flatten() if n3 > 1 else [axes]
    for i, col in enumerate(low_card):
        vc = df[col].value_counts()
        axes[i].pie(vc.values, labels=vc.index.astype(str),
                    autopct="%1.1f%%", startangle=140,
                    colors=sns.color_palette("husl", len(vc)))
        axes[i].set_title(col)
    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "04_piecharts_categorical.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/04_piecharts_categorical.png")

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 3 — MULTIVARIATE ANALYSIS & CORRELATION
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("  STEP 3 — MULTIVARIATE ANALYSIS & CORRELATION")
print("=" * 70)

# ── 3A. Correlation Heatmap ───────────────────────────────────────────────────
if len(num_cols) >= 2:
    corr = df[num_cols].corr()
    fig, ax = plt.subplots(figsize=(max(8, len(num_cols)), max(6, len(num_cols) - 1)))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f",
                cmap="coolwarm", center=0,
                linewidths=0.5, linecolor="#0f172a",
                annot_kws={"size": 9},
                cbar_kws={"shrink": 0.8},
                ax=ax)
    ax.set_title("Correlation Heatmap — Numerical Features",
                 fontsize=14, pad=15)
    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "05_correlation_heatmap.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/05_correlation_heatmap.png")

    # Print top correlations
    print("\n   Top Correlations (|r| > 0.3):")
    pairs = (corr.abs().where(~mask).stack()
                  .reset_index().rename(columns={0: "r",
                                                  "level_0": "Var1",
                                                  "level_1": "Var2"})
                  .sort_values("r", ascending=False))
    strong = pairs[pairs["r"] > 0.3]
    print(strong.to_string(index=False) if not strong.empty else "   (none above 0.3)")

# ── 3B. Pair Plot ─────────────────────────────────────────────────────────────
pair_cols = num_cols[:5]          # limit to 5 for readability
hue_col   = cat_cols[0] if cat_cols else None

if len(pair_cols) >= 2:
    sample_df = df[pair_cols + ([hue_col] if hue_col else [])].dropna().sample(
        min(500, len(df)), random_state=42)
    g = sns.pairplot(sample_df, hue=hue_col if hue_col else None,
                     palette="husl", diag_kind="kde",
                     plot_kws={"alpha": 0.5, "edgecolor": "none", "s": 20},
                     diag_kws={"fill": True, "alpha": 0.6})
    g.figure.suptitle("Pair Plot — Key Numerical Variables",
                       y=1.02, fontsize=14, color="white")
    g.figure.set_facecolor(BG)
    for ax in g.axes.flatten():
        if ax:
            ax.set_facecolor(GRID_CLR)
            ax.tick_params(colors=FG)
    out = os.path.join(PLOTS_DIR, "06_pairplot.png")
    g.figure.savefig(out, dpi=120, bbox_inches="tight", facecolor=BG)
    plt.close()
    print(f"   ✔  Saved → plots/06_pairplot.png")

# ── 3C. Scatter plots — top correlated pairs ─────────────────────────────────
if len(num_cols) >= 2 and "pairs" in dir():
    top_pairs = pairs.head(4).values.tolist() if not pairs.empty else []
    if len(top_pairs) < 1:
        top_pairs = [(num_cols[0], num_cols[1], 0)]

    n_sp = len(top_pairs)
    fig, axes = plt.subplots(1, n_sp, figsize=(n_sp * 5, 5))
    fig.suptitle("Scatter Plots — Top Correlated Pairs",
                 fontsize=14, color=FG, fontweight="bold")
    if n_sp == 1:
        axes = [axes]

    for i, (v1, v2, r) in enumerate(top_pairs):
        ax = axes[i]
        sc = ax.scatter(df[v1], df[v2], c=ACCENT, alpha=0.4,
                        edgecolors="none", s=20)
        # regression line
        m, b = np.polyfit(df[[v1, v2]].dropna()[v1],
                           df[[v1, v2]].dropna()[v2], 1)
        xs = np.linspace(df[v1].min(), df[v1].max(), 100)
        ax.plot(xs, m * xs + b, color="#f97316", linewidth=2, label=f"r={r:.2f}")
        ax.set_xlabel(v1)
        ax.set_ylabel(v2)
        ax.set_title(f"{v1} vs {v2}")
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)

    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "07_scatter_top_pairs.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/07_scatter_top_pairs.png")

# ── 3D. Grouped box plots — numerical by categorical ─────────────────────────
if cat_cols and num_cols:
    grp_cat = cat_cols[0]
    grp_num = num_cols[:3]
    fig, axes = plt.subplots(1, len(grp_num), figsize=(len(grp_num) * 5, 5))
    fig.suptitle(f"Distribution by '{grp_cat}'",
                 fontsize=14, color=FG, fontweight="bold")
    if len(grp_num) == 1:
        axes = [axes]
    for i, nc in enumerate(grp_num):
        ax = axes[i]
        cats = df[grp_cat].dropna().unique()
        data_by_cat = [df[df[grp_cat] == c][nc].dropna() for c in cats]
        bp = ax.boxplot(data_by_cat, patch_artist=True,
                        medianprops=dict(color="#f97316", linewidth=2))
        cmap2 = plt.cm.get_cmap("cool", len(cats))
        for j, box in enumerate(bp["boxes"]):
            box.set_facecolor(cmap2(j))
            box.set_alpha(0.75)
        ax.set_xticklabels([str(c)[:10] for c in cats], rotation=30, ha="right")
        ax.set_title(nc)
        ax.set_ylabel(nc)
        ax.grid(True, alpha=0.3)
    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "08_grouped_boxplots.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/08_grouped_boxplots.png")

# ── 3E. Time-series trend (if date column present) ───────────────────────────
if date_cols and num_cols:
    dc   = date_cols[0]
    nc   = num_cols[0]
    ts   = df[[dc, nc]].dropna().copy()
    ts[dc] = pd.to_datetime(ts[dc])
    ts   = ts.set_index(dc).resample("M")[nc].sum().reset_index()

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.fill_between(ts[dc], ts[nc], alpha=0.25, color=ACCENT)
    ax.plot(ts[dc], ts[nc], color=ACCENT, linewidth=2, marker="o",
            markersize=4)
    ax.set_title(f"Monthly Trend — {nc}", fontsize=13)
    ax.set_xlabel("Month")
    ax.set_ylabel(nc)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "09_monthly_trend.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/09_monthly_trend.png")

# ── 3F. Stacked bar — categorical × categorical ───────────────────────────────
if len(cat_cols) >= 2:
    c1, c2 = cat_cols[0], cat_cols[1]
    ct = pd.crosstab(df[c1], df[c2])
    ct = ct.loc[ct.sum(axis=1).nlargest(10).index]
    fig, ax = plt.subplots(figsize=(12, 5))
    ct.plot(kind="bar", stacked=True, ax=ax,
            colormap="cool", edgecolor="white", linewidth=0.3)
    ax.set_title(f"Stacked Bar — {c1} × {c2}", fontsize=13)
    ax.set_xlabel(c1)
    ax.set_ylabel("Count")
    ax.legend(title=c2, bbox_to_anchor=(1, 1), fontsize=8)
    ax.tick_params(axis="x", rotation=30)
    ax.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    out = os.path.join(PLOTS_DIR, "10_stacked_bar_cat_x_cat.png")
    plt.savefig(out)
    plt.close()
    print(f"   ✔  Saved → plots/10_stacked_bar_cat_x_cat.png")

print("\n" + "=" * 70)
print("  ✅  EDA COMPLETE — All plots saved to ./plots/")
print("=" * 70)
