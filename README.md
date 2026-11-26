# Sale or Subsidy? Measuring whether retail coupons create sales or pay for ones that would happen anyway
 
![Python](https://img.shields.io/badge/Python-3.12-blue) ![SQL](https://img.shields.io/badge/SQL-DuckDB-yellow) ![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811) ![Status](https://img.shields.io/badge/status-in%20progress-orange)
 
A causal analysis of 2.6 million grocery transactions from 2,500 households over two years, asking the question every retailer's promotions budget depends on: **did this campaign create new sales, or did it just give discounts to customers who would have bought anyway?**
 
---
 
## Executive summary
 
| | |
|---|---|
| **Question** | Which coupon campaigns drove incremental spending, and which were mostly a subsidy to existing demand? |
| **Headline result** | TBD |
| **Share of discount spend that was subsidy** | TBD |
| **Recommendation** | TBD |
 
**Why the obvious analysis fails:** before any campaign had started, the households the retailer later targeted were already spending **about 4× more per week** than households it never targeted. A simple targeted-vs-untargeted comparison would credit campaigns with a gap that already existed. This project corrects for that with matched control groups and difference-in-differences (details below).
 
---
 
## The business problem
 
Retailers spend heavily on coupons and targeted promotions, and most report success with numbers like "redeemed coupons" or "sales from promoted products." Those numbers count every purchase made with a coupon, including purchases the customer would have made at full price. A campaign creates value only through **incremental** sales, meaning purchases that would not have happened without it. Every discount given on a purchase that would have happened anyway is a **subsidy**, which is a pure cost.
 
This project measures that split for each major campaign, checks whether apparent gains were just purchases pulled forward from later weeks, and translates the results into a recommendation on where promotion budget should go.
 
---
 
## Data
 
**Source:** [Dunnhumby: The Complete Journey](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey), the complete purchase history of 2,500 households at one retailer over 711 days (102 weeks).
 
| Table | Rows | Contents |
|---|---:|---|
| `transaction_data` | 2,595,732 | Every product purchased: household, basket, day, quantity, sales value and discounts |
| `causal_data` | 36,786,524 | Weekly in-store display and mailer placement by product and store |
| `product` | 92,353 | Department, commodity, brand and size for each product |
| `coupon` | 124,548 | Which products each campaign's coupons apply to |
| `campaign_table` | 7,208 | Which households received which campaigns |
| `coupon_redempt` | 2,318 | Coupon redemptions by household, day and campaign |
| `hh_demographic` | 801 | Age, income, household size and composition (subset of households) |
| `campaign_desc` | 30 | Campaign type and start and end day |
 
All row counts were verified after loading. The raw data is not included in this repository; see [How to reproduce](#how-to-reproduce).
 
**At a glance:** 276,484 shopping trips (about one per household per week), $8.06M in total sales, 30 campaigns between day 224 and day 711, and 1,584 households (63%) targeted by at least one campaign.
 
**Campaign types:**
- **Type A (targeted):** each household receives 16 coupons chosen from its own purchase history. These are the five largest campaigns, reaching 330–1,077 households each.
- **Types B and C (broadcast):** every household in the campaign receives the full coupon set. Most reach fewer than 225 households, and some as few as 12.
---
 
## Key diagnostic: the selection bias
 
The retailer chose whom to target based on past behaviour, so targeted and untargeted households were different before any campaign existed. Days 1–223 precede the first campaign:
 
| Days 1–223 (before any campaign) | Ever targeted | Never targeted | Ratio |
|---|---:|---:|---:|
| Households | 1,583 | 913 | |
| Average weekly spend | $32.80 | $8.30 | 4.0× |
| Median weekly spend | $24.33 | $5.59 | 4.4× |
| Average weekly trips | 1.18 | 0.35 | 3.4× |
| Average basket value | $32.89 | $27.72 | 1.2× |
 
The retailer mainly targeted **frequent** shoppers, not bigger spenders per trip. Two consequences shape the method:
 
1. A naive comparison of targeted vs untargeted households would overstate campaign impact by several hundred percent.
2. Never-targeted households are mostly light, occasional shoppers, so they make poor controls even after matching (poor overlap). Controls are therefore drawn from households that were **not in a given campaign during its window**, including households the retailer targeted at other times, because they come from the same population of frequent shoppers.
---
 
## Methodology
 
### Unit of analysis
Spending is aggregated to **household-week** level, separately for the products each campaign's coupons covered and for total basket spend.
 
### Treatment definition: intent-to-treat
A household counts as treated if it **received** the campaign, whether or not it redeemed a coupon. Comparing redeemers with non-redeemers would be misleading, because people who redeem a coupon for a product are mostly people who already buy that product, which is exactly the subsidy problem being measured. Intent-to-treat answers the business question directly: *what did sending this campaign achieve?*
 
### Scope
The causal analysis covers the five Type A campaigns (8, 13, 18, 26, 30), where sample sizes support reliable confidence intervals. Type B and C campaigns are reported descriptively and pooled by type, since a lift estimate for a 12-household campaign would be mostly noise.
 
### Control group
For each campaign, controls are households that were not in that campaign and not in any overlapping campaign during its window. Each treated household is matched to similar controls on pre-campaign weekly spend, trip frequency and spend on the campaign's products.
 
### Difference-in-differences
For each campaign, the incremental effect is the change in treated households' spending from the pre-period to the campaign period, minus the same change for matched controls:
 
$$
\text{Lift} = (\bar{Y}^{\,treated}_{during} - \bar{Y}^{\,treated}_{before}) - (\bar{Y}^{\,control}_{during} - \bar{Y}^{\,control}_{before})
$$
 
Subtracting each group's own baseline removes fixed differences between the groups. Subtracting the control group's change removes seasonality and store-wide trends. Estimated by regression with household and week fixed effects, with standard errors clustered by household.
 
**Validity checks:**
- **Parallel pre-trends:** treated and control spending must move together before the campaign starts (event-study plot).
- **Placebo test:** the same model run on a fake start date before the real campaign should find no effect.
- **Uncertainty:** 95% confidence intervals from a household-level bootstrap.
### Pull-forward and cannibalisation
- **Pull-forward:** spending is tracked for several weeks after each campaign ends. A dip below baseline means part of the "lift" was purchases moved earlier, not new demand.
- **Cannibalisation:** spending on non-coupon products in the same categories is checked for drops, which would mean customers switched rather than bought more.
---
 
## Metric definitions
 
| Metric | Definition |
|---|---|
| **Net sales** | `sales_value`: what the retailer received, after loyalty discounts |
| **Shelf value** | `sales_value − retail_disc − coupon_match_disc`: full price before discounts |
| **Retailer-funded promo cost** | Loyalty discount + coupon match discount. Manufacturer coupons are excluded because manufacturers reimburse them |
| **Incremental revenue** | DiD lift × treated households × campaign weeks |
| **Subsidy rate** | Share of campaign discount spend that went on purchases that would have happened anyway |
| **Promo ROI** | (Incremental gross margin − retailer-funded promo cost) ÷ retailer-funded promo cost |
 
**Margin assumption:** the dataset has no cost data, so ROI assumes a 25% grocery gross margin, with sensitivity analysis from 20% to 35%.
 
---
 
## Data cleaning
 
Every rule was measured before it was applied, and each one is enforced by an automated check in `src/02_clean_data.py`.
 
| Rule | Rows affected | Reason |
|---|---:|---|
| Exclude `KIOSK-GAS` and `MISC SALES TRAN` departments | 28,109 | Fuel quantities aren't item counts (up to 89,638 per row), misc rows aren't products, and neither is affected by grocery coupons |
| Exclude zero-quantity rows | 14,466 | No product moved: voids and adjustments |
| Exclude positive loyalty discounts | 36 | Discounts can't be positive: data errors |
| Keep zero-value sales with quantity > 0 | 18,850 kept | Free or fully discounted items are promotion behaviour |
 
**Result:** kept 2,553,208 of 2,595,732 rows (98.4%) and $7.39M of $8.06M sales (91.8%). The sales gap is almost entirely fuel. All 2,500 households were retained.
 
**Automated checks (all pass):** no zero or negative quantities, no invalid discounts, no excluded departments, no negative sales, no missing household or basket IDs, and no duplicate rows. Load-time checks confirmed row counts match the source and that every transaction maps to a known product.
 
---
 
## Results
 
### Lift by campaign (Type A)
 
| Campaign | Households targeted | Weekly lift per household | 95% CI | Incremental revenue | Subsidy rate | ROI |
|---|---:|---:|---:|---:|---:|---:|
| 26 | 332 | TBD | TBD | TBD | TBD | TBD |
| 30 | 361 | TBD | TBD | TBD | TBD | TBD |
| 8 | 1,076 | TBD | TBD | TBD | TBD | TBD |
| 13 | 1,077 | TBD | TBD | TBD | TBD | TBD |
| 18 | TBD | TBD | TBD | TBD | TBD | TBD |
 
### Pull-forward
TBD
 
### Cannibalisation
TBD
 
### Type B and C campaigns (descriptive)
TBD
 
---
 
## Dashboard
 
A Power BI dashboard for a category or promotions manager, showing incremental revenue, subsidy rate and ROI by campaign, along with pre/post trends for treated and control households.
 
File: `dashboard/sale_or_subsidy.pbix`. Preview: TBD.
 
---
 
## Recommendations
 
TBD. The full one-page business memo is in `reports/recommendation_memo.md`.
 
---
 
## Limitations
 
- **Observational, not randomised.** Matching and difference-in-differences remove differences we can measure and differences that stay constant over time. They can't rule out unmeasured factors that changed at the same time as a campaign.
- **Personalised targeting.** Type A coupons were chosen from each household's purchase history, so targeted products were already products the household buys. That makes high subsidy rates likely by design, and it is part of what this project measures.
- **Overlapping campaigns.** Many campaigns ran at the same time. Controls exclude households in overlapping campaigns, which shrinks the control pool for busy periods.
- **No cost data.** ROI depends on an assumed margin, so it is reported with a sensitivity range.
- **Intent-to-treat dilution.** Most targeted households never redeemed, so the per-household effect is an average over everyone who received the campaign, not the effect on redeemers.
- **One retailer, one period.** Results describe this retailer's customers and campaigns and may not generalise elsewhere.
- **Partial demographics.** Demographic data covers only 801 of 2,500 households, so segment analysis by demographics is indicative only.
---
 
## Repository structure
 
```
sale-or-subsidy/
├── data/
│   ├── raw/                  # Original CSVs from Kaggle (not tracked in git)
│   └── processed/            # Analysis outputs exported for Power BI (not tracked)
├── src/
│   ├── 01_load_data.py       # Load CSVs into DuckDB, verify row counts
│   ├── 02_clean_data.py      # Cleaning rules and automated quality checks
│   ├── 03_build_analysis_tables.py   # Household-week tables per campaign
│   └── 04_build_controls.py  # Control-group selection and matching
├── notebooks/
│   ├── 01_explore_data.ipynb # Data understanding and selection-bias diagnosis
│   ├── 02_eda.ipynb          # Spending patterns, campaign reach, redemption
│   ├── 03_causal_lift.ipynb  # Difference-in-differences, pre-trends, placebo tests
│   └── 04_pull_forward.ipynb # Pull-forward, cannibalisation, ROI
├── dashboard/
│   └── sale_or_subsidy.pbix  # Power BI dashboard
├── reports/
│   └── recommendation_memo.md
├── requirements.txt
└── README.md
```
 
---
 
## How to reproduce
 
**Requirements:** Python 3.10+ and about 2 GB of free disk space.
 
1. Clone the repository and set up the environment:
```
   git clone https://github.com/Simranverma1/sale-or-subsidy.git
   cd sale-or-subsidy
   python -m venv .venv
   .venv\Scripts\Activate.ps1          # Windows (macOS/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
```
2. Download the dataset from [Kaggle](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey) and place the 8 CSV files in `data/raw/`.
3. Build the database and analysis tables:
```
   python src/01_load_data.py
   python src/02_clean_data.py
   python src/03_build_analysis_tables.py
   python src/04_build_controls.py
```
4. Run the notebooks in order (`01` to `04`).
5. Open `dashboard/sale_or_subsidy.pbix` in Power BI Desktop (Windows).
Every script is idempotent: rerunning it rebuilds its outputs from scratch.
 
---
 
## Tech stack
 
| Area | Tools |
|---|---|
| Database and SQL | DuckDB (CTEs, window functions, multi-table joins) |
| Python | pandas, NumPy, statsmodels, SciPy, matplotlib, seaborn |
| Statistics | Difference-in-differences, fixed-effects regression, matching, bootstrapped confidence intervals, placebo tests |
| BI | Power BI (DAX, Power Query) |
| Workflow | Git, GitHub, VS Code, Jupyter, Claude Code |
 
---
 
## Author
 
**Simran Verma** · [GitHub](https://github.com/Simranverma1)
 
## Data licence
 
The Complete Journey dataset is provided by Dunnhumby and is not redistributed here. The code in this repository is available for review and reuse.
 