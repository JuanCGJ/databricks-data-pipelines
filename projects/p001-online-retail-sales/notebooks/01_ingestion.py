# Databricks notebook source
# MAGIC %md
# MAGIC # 01_ingestion · p001 Online retail sales
# MAGIC
# MAGIC **Step 1 · Ingest (extract + load to bronze).**
# MAGIC Source: UCI Online Retail (`online+retail.zip`, CC BY 4.0).
# MAGIC
# MAGIC Flow: download the zip from UCI → Unity Catalog Volume `p001_bronze.raw_files` (only if missing) → bronze Delta table `p001_bronze.sales_raw` with an **explicit schema**.
# MAGIC
# MAGIC Cell types: **⚙ complete** (just run it) · **✍ to complete** (fill every `____`; the "Complete:" line in each block header says what goes there).

# COMMAND ----------

# ⚙ Install openpyxl: the Excel engine pandas needs to read .xlsx files (pinned version for reproducible runs)
%pip install openpyxl==3.1.5 --quiet

# COMMAND ----------

# ⚙ Restart Python so the freshly installed library can be imported
dbutils.library.restartPython()

# COMMAND ----------

# ⚙ Parameters (widgets): the job overrides them; defaults make the notebook run interactively too
dbutils.widgets.text("catalog", "pipelines")
dbutils.widgets.text("source_url", "https://archive.ics.uci.edu/static/public/352/online+retail.zip")
dbutils.widgets.text("force", "false")

# Read widget values; "force" arrives as text, so convert it to a real boolean
catalog = dbutils.widgets.get("catalog")
source_url = dbutils.widgets.get("source_url")
force = dbutils.widgets.get("force").strip().lower() == "true"

# Derived names: one place to change paths and table names
volume_path = f"/Volumes/{catalog}/p001_bronze/raw_files"
bronze_table = f"{catalog}.p001_bronze.sales_raw"

print(f"catalog      = {catalog}")
print(f"source_url   = {source_url}")
print(f"force        = {force}")
print(f"volume_path  = {volume_path}")
print(f"bronze_table = {bronze_table}")

# COMMAND ----------

# ⚙ Extract: download the zip into the Volume and unzip it, only if the file is missing (idempotent)
import os  # check files and list the Volume
import urllib.request  # download the source file over HTTPS
import zipfile  # unzip .zip files

zip_path = f"{volume_path}/online_retail.zip"
xlsx_path = f"{volume_path}/Online Retail.xlsx"

# Download the zip unless it is already there (force=true downloads again)
if force or not os.path.exists(zip_path):
    print(f"Downloading {source_url} ...")
    urllib.request.urlretrieve(source_url, zip_path)
else:
    print("Zip already in the Volume, skipping download")

# Unzip the Excel file unless it is already there
if force or not os.path.exists(xlsx_path):
    print("Unzipping ...")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(volume_path)
else:
    print("Excel file already in the Volume, skipping unzip")

# Show what the Volume holds, with sizes in MB
for name in sorted(os.listdir(volume_path)):
    size_mb = os.path.getsize(f"{volume_path}/{name}") / 1024 / 1024
    print(f"{name:<30} {size_mb:8.2f} MB")

# COMMAND ----------

# ✍ Load to bronze: read the Excel file with an explicit schema and write it as a Delta table
import pandas as pd  # read the .xlsx file (Spark has no native Excel reader)
from pyspark.sql import functions as F  # column functions: current_timestamp, lit
from pyspark.sql.types import StructType, StructField, StringType  # explicit schema types

# 1. Explicit schema = data contract with the source.
#    Bronze keeps the raw text, so ALL 8 columns are strings; real types are set in silver.
#    Complete: the Spark type for a text column (an instance of the class imported above).
bronze_columns = [
    "InvoiceNo", "StockCode", "Description", "Quantity",
    "InvoiceDate", "UnitPrice", "CustomerID", "Country",
]
bronze_schema = StructType([StructField(c, ____, True) for c in bronze_columns])

# 2. Read the Excel file as text (dtype=str) and turn pandas NaN into None, so Spark sees real NULLs
pdf = pd.read_excel(xlsx_path, dtype=str)
pdf = pdf.where(pd.notna(pdf), None)

# 3. Convert to a Spark DataFrame using the explicit schema (no inference)
df = spark.createDataFrame(pdf, schema=bronze_schema)

# 4. Add lineage metadata columns: when the row was loaded and from which file.
#    Complete: the F function that returns the current date and time.
df = (
    df
    .withColumn("_ingested_at", F.____())
    .withColumn("_source_file", F.lit(xlsx_path))
)

# 5. Write the bronze Delta table. Idempotent: every run replaces the table, never duplicates rows.
#    Complete: the save mode that replaces the existing data.
(
    df.write
    .format("delta")
    .mode("____")
    .saveAsTable(bronze_table)
)
print(f"Written {bronze_table}")

# COMMAND ----------

# ✍ Check bronze (PySpark): row count must match the source (541,909 rows)
# Complete: the DataFrame method that returns the number of rows.
bronze_df = spark.table(bronze_table)

row_count = bronze_df.____()
print(f"Rows in {bronze_table}: {row_count:,} (expected 541,909)")

# Show a few rows to eyeball the raw data and the metadata columns
display(bronze_df.limit(5))

# COMMAND ----------

# ✍ Check bronze (Spark SQL): same count in SQL. The table name comes from the widget via spark.sql
# Complete: the SQL aggregate that counts all rows.
display(spark.sql(f"SELECT ____ AS row_count FROM {bronze_table}"))
