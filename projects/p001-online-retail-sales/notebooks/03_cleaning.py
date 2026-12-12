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
# MAGIC | 5 — Check | Row counts in PySpark and Spark SQL |
# MAGIC
# MAGIC Cells: **⚙ complete** (just run it) · **✍ to complete** (fill every `____`; the `Complete:` line in the cell header says what goes there).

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

# ✍ Read bronze, rename to snake_case and cast to the real types.
# Complete:
#   1. the F function that removes leading and trailing spaces
#   2. the F function that turns text into a timestamp, given a format
#   3. the SQL type for money (exact decimals, 10 digits, 3 after the point)

df_typed = spark.table(bronze_table).select(
    F.col("InvoiceNo").alias("invoice_no"),
    F.col("StockCode").alias("stock_code"),
    F.____("Description").alias("description"),
    F.col("Quantity").cast("int").alias("quantity"),
    F.____("InvoiceDate", "yyyy-MM-dd HH:mm:ss").alias("invoice_date"),
    F.col("UnitPrice").cast("____").alias("unit_price"),
    F.col("CustomerID").cast("int").alias("customer_id"),
    F.col("Country").alias("country"),
    F.col("_ingested_at"),  # keep lineage: when the row reached bronze
)

df_typed.printSchema()
display(df_typed.limit(5))

# COMMAND ----------

# MAGIC %md
# MAGIC **Expected:** `quantity` and `customer_id` int, `invoice_date` timestamp, `unit_price` decimal(10,3), the rest string. No error means every value matched its type.
