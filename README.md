# Tulsa Public Health Dashboard

SQL-backed public health data dashboard visualizing health indicator disparities across Tulsa zip codes. Built as a portfolio project for the Tulsa Health Department Systems Analyst role.

## What It Shows

| Chart | Insight |
|---|---|
| `01_uninsured_by_zip.png` | Uninsured rate by neighborhood — North Tulsa is 3x higher than South Tulsa |
| `02_health_heatmap.png` | All 4 indicators across all neighborhoods — identifies the highest-burden areas at a glance |
| `03_uninsured_yoy_change.png` | 2023→2024 improvement — all neighborhoods improved, but high-burden areas improved slowest |
| `04_er_visits_by_neighborhood.png` | ER visit volume and type — preventable visits are highest in North Tulsa |

## Run It

```bash
python data/seed.py     # creates SQLite database
python dashboard.py     # generates all 4 charts to charts/
```

Requires Python 3.8+, pandas, matplotlib.

```bash
pip install matplotlib pandas
```

## Database Schema

```
zip_codes(zip, neighborhood, region, population)
health_indicators(zip, year, uninsured_pct, obesity_pct, diabetes_pct, mental_health_pct)
er_visits(zip, year, category, visits)
```

All queries in `dashboard.py` use parameterized SQL via `pd.read_sql_query()` — same pattern as SQL Server + SSMS workflow.

## Key Findings

- **North Tulsa (74106)** has the highest uninsured rate (27.9%), obesity rate (38.5%), and most preventable ER visits — consistent across all indicators
- **South Tulsa (74105)** has the lowest rates across all indicators — a 3x disparity in uninsured rate vs North
- All neighborhoods improved 2023→2024, but the highest-burden areas improved the least (0.7–0.8 pp vs 0.4–0.5 pp in lower-burden areas)
- Preventable ER visits are the largest category in all high-burden neighborhoods — suggesting insurance access gaps drive avoidable utilization

## Data Notes

Synthetic dataset modeled on Tulsa Health Department public reports, CDC PLACES data (Tulsa County), and Oklahoma State Department of Health community health assessments.

## Skills Demonstrated

- SQL: multi-table JOINs, conditional aggregation, year-over-year comparison queries
- Python: pandas + sqlite3, multi-chart matplotlib dashboard, headless PNG export
- Data analysis: disparity identification, trend analysis, actionable insight framing
- Public health context: uninsured rates, preventable ER utilization, SDOH indicators
