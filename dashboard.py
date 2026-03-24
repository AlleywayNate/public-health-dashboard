"""
Tulsa Public Health Dashboard
Visualizes health indicator disparities across Tulsa zip codes.
Uses SQLite as the data backend (mimics SQL Server / SSMS workflow).

Run:
    python data/seed.py
    python dashboard.py
"""
import os, sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

DB = os.path.join(os.path.dirname(__file__), "data", "tulsa_health.db")
CHARTS = os.path.join(os.path.dirname(__file__), "charts")
os.makedirs(CHARTS, exist_ok=True)

def q(sql, params=()):
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df

# ── Chart 1: Uninsured rate by zip (2024), colored by region ────────────────
def chart_uninsured():
    df = q("""
        SELECT z.zip, z.neighborhood, z.region, h.uninsured_pct
        FROM health_indicators h
        JOIN zip_codes z ON h.zip = z.zip
        WHERE h.year = 2024
        ORDER BY h.uninsured_pct DESC
    """)
    region_colors = {"North":"#E53935","West":"#FF9800","Central":"#2196F3",
                     "East":"#4CAF50","South":"#9C27B0"}
    colors = [region_colors[r] for r in df["region"]]

    fig, ax = plt.subplots(figsize=(11, 5))
    bars = ax.bar(df["neighborhood"], df["uninsured_pct"], color=colors, edgecolor="white", width=0.7)
    ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=8)
    ax.axhline(df["uninsured_pct"].mean(), color="black", linestyle="--", linewidth=1.2,
               label=f"Tulsa avg: {df['uninsured_pct'].mean():.1f}%")
    ax.set_title("Uninsured Rate by Tulsa Neighborhood (2024)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("% Uninsured")
    ax.set_ylim(0, 35)
    plt.xticks(rotation=25, ha="right")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=v, label=k) for k,v in region_colors.items()] +
              [plt.Line2D([0],[0],color="black",linestyle="--",label=f"Avg: {df['uninsured_pct'].mean():.1f}%")],
              fontsize=8, loc="upper right")
    plt.tight_layout()
    fig.savefig(os.path.join(CHARTS, "01_uninsured_by_zip.png"), dpi=150)
    plt.close(); print("  Chart 1 saved")

# ── Chart 2: Health indicator heatmap (all indicators, all zips) ─────────────
def chart_heatmap():
    df = q("""
        SELECT z.neighborhood, h.uninsured_pct, h.obesity_pct, h.diabetes_pct, h.mental_health_pct
        FROM health_indicators h JOIN zip_codes z ON h.zip = z.zip
        WHERE h.year = 2024
        ORDER BY h.uninsured_pct DESC
    """)
    df = df.set_index("neighborhood")
    df.columns = ["Uninsured %", "Obesity %", "Diabetes %", "Mental Health %"]

    fig, ax = plt.subplots(figsize=(10, 6))
    im = ax.imshow(df.values, aspect="auto", cmap="YlOrRd")
    ax.set_xticks(range(len(df.columns))); ax.set_xticklabels(df.columns, fontsize=10)
    ax.set_yticks(range(len(df.index))); ax.set_yticklabels(df.index, fontsize=9)
    for i in range(len(df.index)):
        for j in range(len(df.columns)):
            ax.text(j, i, f"{df.values[i,j]:.1f}", ha="center", va="center", fontsize=8,
                    color="white" if df.values[i,j] > 30 else "black")
    plt.colorbar(im, ax=ax, label="Rate (%)")
    ax.set_title("Health Indicator Heatmap by Neighborhood (2024)", fontsize=13, fontweight="bold", pad=12)
    plt.tight_layout()
    fig.savefig(os.path.join(CHARTS, "02_health_heatmap.png"), dpi=150)
    plt.close(); print("  Chart 2 saved")

# ── Chart 3: Year-over-year improvement in uninsured rate ───────────────────
def chart_yoy():
    df = q("""
        SELECT z.neighborhood,
               MAX(CASE WHEN h.year=2023 THEN h.uninsured_pct END) AS y2023,
               MAX(CASE WHEN h.year=2024 THEN h.uninsured_pct END) AS y2024
        FROM health_indicators h JOIN zip_codes z ON h.zip=z.zip
        GROUP BY z.neighborhood
        ORDER BY y2023 DESC
    """)
    df["change"] = df["y2024"] - df["y2023"]

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ["#4CAF50" if v < 0 else "#E53935" for v in df["change"]]
    bars = ax.barh(df["neighborhood"], df["change"], color=colors, edgecolor="white")
    ax.bar_label(bars, fmt="%.1f pp", padding=3, fontsize=8)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_title("Change in Uninsured Rate 2023→2024 (percentage points)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Change (pp) — Green = Improvement")
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(CHARTS, "03_uninsured_yoy_change.png"), dpi=150)
    plt.close(); print("  Chart 3 saved")

# ── Chart 4: ER visits by category for highest-burden zip codes ─────────────
def chart_er():
    df = q("""
        SELECT z.neighborhood, e.category, SUM(e.visits) as visits
        FROM er_visits e JOIN zip_codes z ON e.zip=z.zip
        WHERE e.year=2023
        GROUP BY z.neighborhood, e.category
        ORDER BY visits DESC
    """)
    pivot = df.pivot(index="neighborhood", columns="category", values="visits").fillna(0)
    pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).index]

    fig, ax = plt.subplots(figsize=(11, 5))
    bottom = pd.Series([0]*len(pivot), index=pivot.index)
    colors = {"Preventable":"#E53935","Chronic":"#FF9800","Injury":"#2196F3"}
    for cat, color in colors.items():
        if cat in pivot.columns:
            ax.bar(pivot.index, pivot[cat], bottom=bottom, label=cat, color=color, edgecolor="white")
            bottom += pivot[cat]
    ax.set_title("ER Visits by Category — Highest-Burden Tulsa Neighborhoods (2023)", fontsize=12, fontweight="bold", pad=12)
    ax.set_ylabel("Annual ER Visits")
    plt.xticks(rotation=20, ha="right")
    ax.legend(title="Visit Type")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(CHARTS, "04_er_visits_by_neighborhood.png"), dpi=150)
    plt.close(); print("  Chart 4 saved")

if __name__ == "__main__":
    print("Generating dashboard charts...")
    chart_uninsured()
    chart_heatmap()
    chart_yoy()
    chart_er()
    print("\nDone. Charts saved to charts/")
