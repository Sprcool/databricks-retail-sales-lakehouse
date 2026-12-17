# Databricks notebook source
# MAGIC %md
# MAGIC # Day 1: workspace setup and COPY INTO smoke test
# MAGIC Creates the catalog, schemas and landing volume, then proves how COPY INTO behaves.
# MAGIC Safe to re-run. The catalog is a widget, so nothing is hardcoded.

# COMMAND ----------

dbutils.widgets.text("catalog", "retail_dev")
catalog = dbutils.widgets.get("catalog")
print("Using catalog:", catalog)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Catalog, schemas and landing volume
# MAGIC If CREATE CATALOG is blocked on your workspace, set the `catalog` widget to a catalog you
# MAGIC already have and re-run. Record what you had to change.

# COMMAND ----------

try:
    spark.sql(f"CREATE CATALOG IF NOT EXISTS {catalog}")
except Exception as e:
    print(f"Could not create catalog '{catalog}': {e}")
    print("Set the 'catalog' widget to an existing catalog and re-run.")
    raise

for schema in ["landing", "bronze", "silver", "gold", "ref", "ops", "governance"]:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")

spark.sql(f"CREATE VOLUME IF NOT EXISTS {catalog}.landing.raw")
display(spark.sql(f"SHOW SCHEMAS IN {catalog}"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Smoke test: COPY INTO is idempotent per file path

# COMMAND ----------

smoke_dir = f"/Volumes/{catalog}/landing/raw/_smoke"
table = f"{catalog}.ops.smoke_copy_into"

dbutils.fs.mkdirs(smoke_dir)
dbutils.fs.put(f"{smoke_dir}/smoke_1.csv", "id,value\n1,a\n2,b\n3,c\n", True)

spark.sql(f"DROP TABLE IF EXISTS {table}")
spark.sql(f"CREATE TABLE {table}")

copy_sql = f"""
COPY INTO {table}
FROM (
  SELECT *, _metadata.file_path AS _source_file, current_timestamp() AS _ingest_ts
  FROM '{smoke_dir}/'
)
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'false')
COPY_OPTIONS ('mergeSchema' = 'true')
"""

print("run 1:", spark.sql(copy_sql).collect()[0].asDict())
n1 = spark.table(table).count()
print("rows after run 1:", n1)
assert n1 == 3, f"expected 3 rows, got {n1}"

print("run 2:", spark.sql(copy_sql).collect()[0].asDict())
n2 = spark.table(table).count()
print("rows after run 2 (same file, nothing new):", n2)
assert n2 == 3, f"expected 3 rows (idempotent), got {n2}"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Incident 1 in miniature: the same data under a new file name loads again
# MAGIC COPY INTO tracks file paths, not content. This is why Silver must dedupe on the business key.

# COMMAND ----------

dbutils.fs.cp(f"{smoke_dir}/smoke_1.csv", f"{smoke_dir}/smoke_1_renamed.csv")
spark.sql(copy_sql)
n3 = spark.table(table).count()
print("rows after renamed copy:", n3)
assert n3 == 6, f"expected 6 rows (duplicates loaded), got {n3}"
display(spark.sql(f"SELECT _source_file, count(*) AS rows FROM {table} GROUP BY 1"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Clean up the smoke-test objects

# COMMAND ----------

spark.sql(f"DROP TABLE IF EXISTS {table}")
dbutils.fs.rm(smoke_dir, True)
print("cleaned up")