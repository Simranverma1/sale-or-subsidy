import duckdb
from pathlib import Path

DB_PATH = Path("data/sale_or_subsidy.duckdb")
EXCLUDED_DEPTS = ("KIOSK-GAS", "MISC SALES TRAN")

con = duckdb.connect(str(DB_PATH))

# 1. Log how many raw rows each cleaning rule affects
log = con.sql(f"""
    SELECT
        COUNT(*)                                                       AS raw_rows,
        SUM(CASE WHEN p.department IN {EXCLUDED_DEPTS} THEN 1 ELSE 0 END) AS non_grocery_rows,
        SUM(CASE WHEN t.quantity = 0          THEN 1 ELSE 0 END)         AS zero_quantity_rows,
        SUM(CASE WHEN t.retail_disc > 0       THEN 1 ELSE 0 END)         AS bad_discount_rows,
        SUM(CASE WHEN p.product_id IS NULL    THEN 1 ELSE 0 END)         AS unknown_product_rows
    FROM raw_transaction_data t
    LEFT JOIN raw_product p ON p.product_id = t.product_id
""").df()
print("Rows affected by each rule (rules can overlap):")
print(log.T.to_string(header=False), "\n")

# 2. Build the clean table
con.execute(f"""
    CREATE OR REPLACE TABLE clean_transactions AS
    SELECT
        t.household_key,
        t.basket_id,
        t.day,
        t.week_no,
        t.trans_time,
        t.store_id,
        t.product_id,
        p.department,
        p.commodity_desc,
        p.brand,
        t.quantity,
        t.sales_value                                       AS net_sales,
        t.sales_value - t.retail_disc - t.coupon_match_disc AS shelf_value,
        t.sales_value + t.coupon_disc                       AS customer_paid,
        -t.retail_disc                                      AS loyalty_discount,
        -t.coupon_disc                                      AS coupon_discount,
        -t.coupon_match_disc                                AS coupon_match_discount,
        t.coupon_disc < 0                                   AS used_coupon
    FROM raw_transaction_data t
    JOIN raw_product p ON p.product_id = t.product_id
    WHERE COALESCE(p.department, '') NOT IN {EXCLUDED_DEPTS}
      AND t.quantity > 0
      AND t.retail_disc <= 0
""")

# 3. Automated data-quality checks: each query counts rule violations, so all must be 0
checks = {
    "no zero or negative quantities": "SELECT COUNT(*) FROM clean_transactions WHERE quantity <= 0",
    "no positive (invalid) discounts": "SELECT COUNT(*) FROM clean_transactions WHERE loyalty_discount < 0",
    "no fuel or misc departments":    f"SELECT COUNT(*) FROM clean_transactions WHERE department IN {EXCLUDED_DEPTS}",
    "no negative sales":              "SELECT COUNT(*) FROM clean_transactions WHERE net_sales < 0",
    "no missing household/basket":    "SELECT COUNT(*) FROM clean_transactions WHERE household_key IS NULL OR basket_id IS NULL",
    "no duplicate rows":              "SELECT COUNT(*) - (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM clean_transactions)) FROM clean_transactions",
}
for name, sql in checks.items():
    violations = con.execute(sql).fetchone()[0]
    assert violations == 0, f"FAILED: {name} ({violations} rows)"
    print(f"PASS  {name}")

# 4. Summary: how much data we kept
kept = con.execute("""
    SELECT
        (SELECT COUNT(*) FROM clean_transactions)                       AS clean_rows,
        (SELECT COUNT(*) FROM raw_transaction_data)                     AS raw_rows,
        (SELECT SUM(net_sales) FROM clean_transactions)                 AS clean_sales,
        (SELECT SUM(sales_value) FROM raw_transaction_data)             AS raw_sales,
        (SELECT COUNT(DISTINCT household_key) FROM clean_transactions)  AS households
""").fetchone()
print(f"\nKept {kept[0]:,} of {kept[1]:,} rows ({kept[0]/kept[1]:.1%})")
print(f"Kept ${kept[2]:,.0f} of ${kept[3]:,.0f} sales ({kept[2]/kept[3]:.1%})")
print(f"Households: {kept[4]:,}")

con.close()