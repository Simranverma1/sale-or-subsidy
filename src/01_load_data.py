import duckdb
from pathlib import Path

RAW_DIR = Path("data/raw")
DB_PATH = Path("data/sale_or_subsidy.duckdb")

con = duckdb.connect(str(DB_PATH))

for csv_file in sorted(RAW_DIR.glob("*.csv")):
    table = csv_file.stem
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_{table} AS
        SELECT * FROM read_csv_auto('{csv_file.as_posix()}', header = true)
    """)
    rows = con.execute(f"SELECT COUNT(*) FROM raw_{table}").fetchone()[0]
    cols = len(con.execute(f"DESCRIBE raw_{table}").fetchall())
    print(f"{table:<22}{rows:>12,} rows {cols:>4} cols")

con.close()
print(f"\nDatabase saved to {DB_PATH}")