# Databricks notebook source
# Bronze ingestion (US-1): land files from the landing volume into append-only Bronze Delta tables.
# Idempotent: COPY INTO skips files it has already loaded, so a re-run inserts 0 rows.
# Nothing environment-specific is hardcoded: catalog and landing root are widgets.
# Technical columns follow the playbook standard (A2): _source_file, _ingest_ts, _batch_id.

# COMMAND ----------
from datetime import datetime, timezone

dbutils.widgets.text("catalog", "retail_dev")
dbutils.widgets.text("landing_root", "/Volumes/retail_dev/landing/raw")
dbutils.widgets.text("batch_id", "")          # leave empty for a timestamp-based id

catalog = dbutils.widgets.get("catalog")
root = dbutils.widgets.get("landing_root")
batch_id = dbutils.widgets.get("batch_id") or datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
print(f"catalog={catalog}  landing_root={root}  batch_id={batch_id}")

# COMMAND ----------
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.bronze")


def load_bronze(source_dir, table, pattern="*/*/*/*.csv"):
    """COPY INTO one source folder (layout: <source_dir>/yyyy/mm/dd/<file>.csv) into a Bronze table.

    All business columns stay strings (inferSchema=false). Three technical columns are added:
    _source_file, _ingest_ts, _batch_id.
    """
    spark.sql(f"CREATE TABLE IF NOT EXISTS {catalog}.bronze.{table}")
    result = spark.sql(f"""
        COPY INTO {catalog}.bronze.{table}
        FROM (
            SELECT *,
                   _metadata.file_path     AS _source_file,
                   current_timestamp()     AS _ingest_ts,
                   '{batch_id}'            AS _batch_id
            FROM '{root}/{source_dir}/'
        )
        FILEFORMAT = CSV
        PATTERN = '{pattern}'
        FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'false', 'mergeSchema' = 'true')
        COPY_OPTIONS ('mergeSchema' = 'true')
    """)
    print(table, "->", result.collect()[0].asDict())
    return result


# COMMAND ----------
for src, tbl in [("pos", "pos_sales"),
                 ("masters/store", "store_master"),
                 ("masters/product", "product_master")]:
    load_bronze(src, tbl)