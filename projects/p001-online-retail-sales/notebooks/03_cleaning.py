# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03_cleaning · p001 Online retail sales
# MAGIC
# MAGIC **Step 3 · Clean (silver).** Turn bronze (all text) into a typed, clean table, using the rules decided in `02_exploration` section 10.
# MAGIC
# MAGIC ```
# MAGIC p001_bronze.sales_raw ──types──▶ ──filters + flags──▶ ──dedupe──▶ p001_silver.sales
# MAGIC ```
# MAGIC
# MAGIC | Section | What it does |
# MAGIC |---|---|
# MAGIC | 1 — Setup | Imports, parameter, table names |
# MAGIC | 2 — Types | snake_case names, real types, trimmed text (PySpark) |
# MAGIC | 3 — Filters + flags | Drop non-sales, flag cancellations and non-products (Spark SQL) |
# MAGIC | 4 — Write | Remove duplicates, write silver (PySpark) |
# MAGIC | 5 — Check | Counts in PySpark and Spark SQL |
# MAGIC
# MAGIC Cells: **⚙ complete** (just run it) · **✍ to write** (replace every `____` with code; the cell header says what the code must do and where to look in `docs/cheatsheet.md`).

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1 — Setup

# COMMAND ----------

# ⚙ Imports, parameter and table names
from pyspark.sql import functions as F  # column functions: col, trim, to_timestamp

# Widget: the job can point the notebook to another catalog
dbutils.widgets.text("catalog", "pipelines")
catalog = dbutils.widgets.get("catalog")

bronze_table = f"{catalog}.p001_bronze.sales_raw"
silver_table = f"{catalog}.p001_silver.sales"
print(f"{bronze_table} → {silver_table}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2 — Types
# MAGIC
# MAGIC Bronze is all text. Silver gives each column a snake_case name and the type planned in `01_ingestion` section 3. A plain `cast` **fails** on a bad value: that is wanted, a broken data contract must stop the pipeline (step 2 counted 0 bad values).

# COMMAND ----------

# ✍ Read bronze and build one select that renames every column to snake_case and gives it its silver type.
# Write one line per ____ (the first line is the pattern), in this order:
#   StockCode   → stock_code    text, as is
#   Description → description   text, without spaces at the start and the end
#   Quantity    → quantity      int
#   InvoiceDate → invoice_date  timestamp, format "yyyy-MM-dd HH:mm:ss"
#   UnitPrice   → unit_price    decimal(10,3) (money: exact decimals, never float)
#   CustomerID  → customer_id   int
#   Country     → country       text, as is
# Cheat sheet: §3.1 (rename + cast), §3.2 (trim, parse timestamp)

df_typed = spark.table(bronze_table).select(
    F.col("InvoiceNo").alias("invoice_no"),
    F.col("StockCode").alias("stock_code"),
    F.col("Description").alias("description"),
    F.trim(F.col("Quantity")).alias("quantity").cast("int"),
    F.to_timestamp("InvoiceDate", "yyyy-MM-dd HH:mm:ss").alias("invoice_date"),
    F.col("UnitPrice").alias("unit_price").cast("decimal(10,3)"),
    F.col("CustomerID").alias("customer_id").cast("int"),
    F.col("Country").alias("country"),
    F.col("_ingested_at"),  # keep lineage: when the row reached bronze
)

df_typed.createOrReplaceTempView("sales_typed")  
# name for the SQL cell in section 3
df_typed.printSchema()

# COMMAND ----------

# MAGIC %md
# MAGIC **Expected:** `quantity` and `customer_id` int, `invoice_date` timestamp, `unit_price` decimal(10,3), the rest string. No error means every value matched its type.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3 — Filters + flags
# MAGIC
# MAGIC The rules from `02_exploration` section 10, in Spark SQL. Silver **flags** rows that are still useful (cancellations for net revenue, non-products for totals) and **drops** rows that are not sales.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ✍ Keep only real sales and cancellations, and add two flag columns. Write each ____ as one SQL expression:
# MAGIC --   1. is_cancelled: TRUE when the invoice number starts with C
# MAGIC --   2. is_product:   TRUE when the stock code is 5 digits followed by optional letters (the pattern from step 2)
# MAGIC --   3. WHERE: three rules joined with AND, each written as what to KEEP:
# MAGIC --        drop adjustment invoices (start with A)
# MAGIC --        drop negative quantities that are NOT cancellations
# MAGIC --        drop unit price zero
# MAGIC -- Cheat sheet: §2.10 (LIKE / RLIKE patterns), §3.3 (flag columns), §3.4 (drop rows with several rules)
# MAGIC
# MAGIC CREATE OR REPLACE TEMP VIEW sales_filtered AS
# MAGIC SELECT *,
# MAGIC CASE WHEN invoice_no LIKE 'C%' THEN True ELSE False END AS is_cancelled,
# MAGIC CASE WHEN stock_code RLIKE '^[0-9]{5}[A-Za-z]*$' THEN True ELSE False END AS is_product
# MAGIC FROM sales_typed
# MAGIC WHERE NOT (invoice_no LIKE 'A%' OR (invoice_no NOT LIKE 'C%' AND quantity < 0) OR unit_price <= 0)

# COMMAND ----------

# MAGIC %md
# MAGIC **Expected:** `OK`. The view holds no data yet: Spark runs the query when section 4 writes it.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4 — Write silver
# MAGIC
# MAGIC Back to PySpark: remove exact duplicates (same 8 source values) and write the Delta table. Overwrite makes reruns safe.

# COMMAND ----------

# ✍ Remove duplicates and write the silver table. Write each ____ as one line:
#   1. df_silver: read the view sales_filtered as a DataFrame, then drop duplicates on data_columns
#   2. write df_silver to silver_table: overwrite mode, option overwriteSchema "true", saveAsTable
# Cheat sheet: §3.5 (SQL view → DataFrame), §3.6 (duplicates), §3.7 (write)

data_columns = ["invoice_no", "stock_code", "description", "quantity",
                "invoice_date", "unit_price", "customer_id", "country"]

df_silver = spark.table("sales_filtered").dropDuplicates(data_columns)
df_silver.write.mode("overwrite").option("overwriteSchema","true").saveAsTable(silver_table)
print(f"Written {silver_table}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5 — Check silver
# MAGIC
# MAGIC Bronze has **541,909** rows. Silver should be a bit smaller: roughly 2,500 non-sales and 5,000 duplicates gone.

# COMMAND ----------

# ✍ PySpark: compare row counts. Write each ____ as one expression:
#   1. bronze_rows: number of rows in bronze_table
#   2. silver_rows: number of rows in silver_table
# Cheat sheet: §3.9 (counts)

bronze_rows = spark.table(bronze_table).count()
silver_rows = spark.table(silver_table).count()
print(f"bronze {bronze_rows:,} → silver {silver_rows:,} ({bronze_rows - silver_rows:,} rows removed)")

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ✍ Spark SQL: one row of checks on silver. Replace ____ with a SELECT list of these 5 columns:
# MAGIC --   total_rows        all rows
# MAGIC --   cancelled_rows    rows flagged as cancelled
# MAGIC --   non_product_rows  rows NOT flagged as product
# MAGIC --   bad_price_rows    rows with unit_price <= 0 (must be 0)
# MAGIC --   adjust_rows       rows whose invoice_no starts with A (must be 0)
# MAGIC -- Cheat sheet: §2.9 (COUNT_IF), §3.8 (table name from the widget), §3.9 (counts)
# MAGIC SELECT
# MAGIC   COUNT(*)                      AS total_rows,
# MAGIC   COUNT_IF(is_cancelled)        AS cancelled_rows,
# MAGIC   COUNT_IF(NOT is_product)      AS non_product_rows,
# MAGIC   COUNT_IF(unit_price <= 0)     AS bad_price_rows,
# MAGIC   COUNT_IF(invoice_no LIKE 'A%') AS adjust_rows
# MAGIC FROM IDENTIFIER(:catalog || '.p001_silver.sales')

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** `bad_price_rows` and `adjust_rows` are **0**. `cancelled_rows` and `non_product_rows` are a bit below the step 2 findings table (rows 1 and 3), because duplicates are gone.