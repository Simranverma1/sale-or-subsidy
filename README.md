# Sale or Subsidy? Do retail coupons create sales, or just pay for ones that would happen anyway?

> 🚧 Work in progress: data pipeline complete, causal analysis underway.

## The business question
Retailers spend heavily on coupon campaigns. A campaign only creates value if it drives
**incremental** purchases, meaning sales that would not have happened without it.
Discounts given to customers who would have bought anyway are a **subsidy**, not a sale.
This project measures which one each campaign actually delivered.

## Data
[Dunnhumby: The Complete Journey](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey):
2,500 households, 102 weeks, 2.6M transactions, 30 marketing campaigns, plus coupons,
redemptions, products and demographics.

The data is not included in this repo. To reproduce, download it from Kaggle and place
the 8 CSV files in `data/raw/`.

## Key finding so far: the naive analysis would be badly wrong
Before any campaign started (days 1–223), households the retailer later targeted were
**already spending ~4× more per week** than households it never targeted ($32.80 vs $8.30)
and shopping **3.4× more often**. Comparing targeted vs untargeted households directly would
credit campaigns with growth that existed beforehand. The analysis therefore uses matched
control groups and difference-in-differences instead.

## Pipeline
| Step | Script | What it does |
|---|---|---|
| 1 | `src/01_load_data.py` | Loads all 8 CSVs into a DuckDB database (row counts verified against source) |
| 2 | `src/02_clean_data.py` | Applies documented cleaning rules and runs 6 automated data-quality checks |

**Cleaning rules:** excluded fuel and miscellaneous non-product departments, zero-quantity
rows (voids) and 36 rows with invalid positive discounts. Kept 98.4% of rows and 91.8% of sales;
the sales gap is almost entirely fuel, which grocery coupons do not affect.

## How to run
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/01_load_data.py
python src/02_clean_data.py
```

## Tech stack
SQL (DuckDB) · Python (pandas, statsmodels, SciPy) · Jupyter · Power BI

## Roadmap
- [x] Data loading and validation
- [x] Exploration and selection-bias diagnosis
- [x] Cleaning with automated quality checks
- [ ] Household-week analysis tables
- [ ] Difference-in-differences lift estimates with confidence intervals
- [ ] Pull-forward and cannibalisation analysis
- [ ] Power BI dashboard
- [ ] Business recommendation memo