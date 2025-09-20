# save_and_query_parquet.py
import duckdb

# This script just shows how to read the previously-written Parquet file
# without recreating tables (useful after you've already run starwars_lab.py).
con = duckdb.connect(database=":memory:")
print("Connected to DuckDB (in-memory)")

rows = con.execute("SELECT * FROM 'data/jedi.parquet' ORDER BY midichlorians DESC").fetchall()
print("Read from data/jedi.parquet:")
print(rows)