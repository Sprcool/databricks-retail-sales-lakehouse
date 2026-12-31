# Databricks notebook source
# Verifies Bronze against the generator's known answers for the 6-day dataset (10-15 Dec 2026).
# Prints every check first, then fails if any check is wrong.

# COMMAND ----------
dbutils.widgets.text("catalog", "retail_dev")
catalog = dbutils.widgets.get("catalog")
days = 6                                   # number of daily POS files generated
pos = f"{catalog}.bronze.pos_sales"


def q(sql):
    return spark.sql(sql).collect()[0][0]


checks = [
    # name, actual, expected
    ("pos rows (incl. duplicates)", q(f"SELECT count(*) FROM {pos}"), 202_000 * days),
    ("distinct source files",       q(f"SELECT count(DISTINCT _source_file) FROM {pos}"), days),
    ("store master rows",           q(f"SELECT count(*) FROM {catalog}.bronze.store_master"), 200),
    ("product master rows",         q(f"SELECT count(*) FROM {catalog}.bronze.product_master"), 5_000),
    ("null unit_price",             q(f"SELECT count(*) FROM {pos} WHERE unit_price IS NULL"), 1_000 * days),
    ("negative quantity",           q(f"SELECT count(*) FROM {pos} WHERE CAST(quantity AS INT) < 0"), 600 * days),
    ("orphan store_id 9999",        q(f"SELECT count(*) FROM {pos} WHERE store_id = '9999'"), 50 * days),
    ("future-dated orders",         q(f"SELECT count(*) FROM {pos} WHERE CAST(order_ts AS TIMESTAMP) > current_timestamp()"), 20 * days),
    ("duplicate order_line_id",     q(f"SELECT count(*) - count(DISTINCT order_line_id) FROM {pos}"), 2_000 * days),
    ("rows missing metadata cols",  q(f"SELECT count(*) FROM {pos} WHERE _source_file IS NULL OR _ingest_ts IS NULL OR _batch_id IS NULL"), 0),
]

failed = []
for name, actual, expected in checks:
    ok = actual == expected
    print(f"{'PASS' if ok else 'FAIL'}  {name:<30} actual={actual:>10,}  expected={expected:>10,}")
    if not ok:
        failed.append(name)

assert not failed, f"Failed checks: {failed}"
print("\nAll Bronze checks passed")