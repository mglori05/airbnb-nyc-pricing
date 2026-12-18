# Airbnb New York: Pricing a Room

## Project Question
How do borough and room type affect Airbnb listing prices in New York City, and which listings offer good value?

## Dataset
- **Source:** Kaggle — New York City Airbnb Open Data (2019)
- **Link:** https://www.kaggle.com/datasets/dgomonov/new-york-city-airbnb-open-data
- **Raw file:** `AB_NYC_2019.csv` (48,895 rows × 16 columns)
- **Cleaned file:** `airbnb_nyc_clean.csv` (48,834 rows — 61 records removed)

## Key Findings
- **Borough** is the single biggest price driver: Manhattan median $150 vs Bronx $65 (2.3×)
- **Room type** adds a consistent premium: Entire home $211 avg vs Shared room $70 avg (2.4×)
- **OLS R² = 0.453** — borough + room type together explain 45% of log-price variance
- **Good value** listings: 2,583 qualify (price ≤ $69, 10+ reviews, 90+ days available) — mostly Queens near JFK/LGA

## Project Structure
```
archive (6)/AB_NYC_2019.csv   ← raw dataset
airbnb_nyc_clean.csv          ← cleaned dataset (48,834 rows)
report.html                   ← full HTML data analysis report (16 sections)
app.py                        ← Streamlit interactive dashboard
analysis.ipynb                ← Jupyter notebook with all analysis steps
requirements.txt              ← Python dependencies
README.md                     ← this file
```

## How to Run the Streamlit App

### Prerequisites
```bash
pip install -r requirements.txt
```

### Run
```bash
streamlit run app.py
```
Then open http://localhost:8501 in your browser.

### Pages
| Page | What it shows |
|------|--------------|
| Data Table | Searchable, filterable table + CSV download |
| Profile | Shape, dtypes, describe, borough/room counts |
| Distribution | Histogram + stats for any numeric column |
| Statistics | Group summary, 95% CI, permutation test |
| Correlation | Pearson matrix, top pairs, scatter plot |
| Visualisation | Map, box plot, room-type share, median heatmap |
| Insights & Conclusion | Price checker, neighbourhood leaderboard, top 5 insights, project answer |

### Sidebar Filters
All pages respond to:
- **Borough** — filter to one of 5 NYC boroughs or All
- **Room Type** — Entire home/apt, Private room, Shared room, or All
- **Price Range** — slider (USD/night)
- **Maximum Minimum Nights** — slider

## Deployed App
_Link to be added after deployment:_  
`https://` ← paste your Streamlit Cloud URL here

## Student Details
- **Name:** Maria Glori KA
- **Roll No.:** 26250156
- **Branch:** MCA, 1st Year
- **College:** St. Aloysius
- **Date:** 19/12/2026
- **Project:** P10
