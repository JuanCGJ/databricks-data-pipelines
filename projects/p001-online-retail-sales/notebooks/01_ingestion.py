# Databricks notebook source
# MAGIC %md
# MAGIC # 01_ingestion · p001 Online retail sales
# MAGIC
# MAGIC **Step 1 · Ingest (extract + load to bronze).** Source: UCI Online Retail (`online+retail.zip`, CC BY 4.0).
# MAGIC
# MAGIC ```
# MAGIC UCI zip ──download──▶ Volume p001_bronze.raw_files ──explicit schema──▶ Delta table p001_bronze.sales_raw
# MAGIC ```
# MAGIC
# MAGIC | Section | What it does |
# MAGIC |---|---|
# MAGIC | 1 — Setup | Library, imports, parameters, paths |
# MAGIC | 2 — Extract | Download and unzip the source into the Volume (only if missing) |
# MAGIC | 3 — Quick look | First rows, info and summary of the raw file |
# MAGIC | 4 — Load | Raw file → bronze Delta table with an explicit schema |
# MAGIC | 5 — Check | Row count in PySpark and Spark SQL |
# MAGIC
# MAGIC Cells: **⚙ complete** (just run it) · **✍ to complete** (fill every `____`; the `Complete:` line in the cell header says what goes there).

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1 — Setup
# MAGIC
# MAGIC The source is an Excel file, so pandas needs the **openpyxl** engine. Parameters are **widgets**: the job overrides them, and the defaults let the notebook run interactively.

# COMMAND ----------

# ⚙ Install the Excel engine for pandas (pinned version for reproducible runs). %pip must stay alone in its cell
%pip install openpyxl==3.1.5 --quiet

# COMMAND ----------

# ⚙ Imports, parameters and paths
import os  # check files and list the Volume
import urllib.request  # download the source file over HTTPS
import zipfile  # unzip .zip files
import pandas as pd  # read the .xlsx file (Spark has no native Excel reader)
from pyspark.sql import functions as F  # column functions: current_timestamp, lit
from pyspark.sql.types import StructType, StructField, StringType  # explicit schema types

# Widgets: job parameters with interactive defaults ("force" arrives as text, so convert it to a boolean)
dbutils.widgets.text("catalog", "pipelines")
dbutils.widgets.text("source_url", "https://archive.ics.uci.edu/static/public/352/online+retail.zip")
dbutils.widgets.text("force", "false")
catalog = dbutils.widgets.get("catalog")
source_url = dbutils.widgets.get("source_url")
force = dbutils.widgets.get("force").strip().lower() == "true"

# Derived names: one place to change paths and table names
volume_path = f"/Volumes/{catalog}/p001_bronze/raw_files"
zip_path = f"{volume_path}/online_retail.zip"
xlsx_path = f"{volume_path}/Online Retail.xlsx"
bronze_table = f"{catalog}.p001_bronze.sales_raw"

print(f"catalog={catalog} | force={force}\nsource_url={source_url}\nvolume_path={volume_path}\nbronze_table={bronze_table}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2 — Extract: source → Volume
# MAGIC
# MAGIC The pipeline downloads the source itself (data never passes through a laptop). The cell is **idempotent**: if the file is already in the Volume it skips the download, unless `force=true`.

# COMMAND ----------

# ⚙ Download the zip and unzip the Excel file, only if missing (force=true redoes both)
if force or not os.path.exists(zip_path):
    print(f"Downloading {source_url} ...")
    urllib.request.urlretrieve(source_url, zip_path)
else:
    print("Zip already in the Volume, skipping download")

if force or not os.path.exists(xlsx_path):
    print("Unzipping ...")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(volume_path)
else:
    print("Excel file already in the Volume, skipping unzip")

# List the Volume with sizes in MB
for name in sorted(os.listdir(volume_path)):
    print(f"{name:<30} {os.path.getsize(f'{volume_path}/{name}') / 1024 / 1024:8.2f} MB")

# COMMAND ----------

# MAGIC %md
# MAGIC **Expected:** `online_retail.zip` and `Online Retail.xlsx` (about 22 MB) in the Volume.
# MAGIC
# MAGIC ## 3 — Quick look at the source
# MAGIC
# MAGIC Before defining the schema, look at the raw file: columns, inferred types, nulls and ranges. What we see here informs the explicit schema in section 4.

# COMMAND ----------

# ⚙ Load the raw file with inferred types (fine for a quick look) and show first rows, info and summary
pdf_look = pd.read_excel(xlsx_path)

display(pdf_look.head(10))  # first rows
pdf_look.info()  # columns, inferred types and non-null counts
display(pdf_look.describe().reset_index())  # numeric summary: min, max, mean, quartiles

# COMMAND ----------

# MAGIC %md
# MAGIC **Interpretation → schema decision.** pandas infers `Quantity` int64, `InvoiceDate` datetime64, `UnitPrice` and `CustomerID` float64 (CustomerID only because of nulls), and the rest object (text). `InvoiceNo` has a `C` prefix on cancellations, `Description` and `CustomerID` have nulls, and `describe()` shows negative quantities and prices.
# MAGIC
# MAGIC | Column | Bronze | Silver (planned) | Reason |
# MAGIC |---|---|---|---|
# MAGIC | InvoiceNo | STRING | STRING | `C` prefix marks cancellations, so it is a code, not a number |
# MAGIC | StockCode | STRING | STRING | mixed codes like `85123A`, `POST` |
# MAGIC | Description | STRING | STRING | free text, has nulls |
# MAGIC | Quantity | STRING | INT | whole numbers, negatives on cancellations |
# MAGIC | InvoiceDate | STRING | TIMESTAMP | date + time of the invoice |
# MAGIC | UnitPrice | STRING | DECIMAL(10,3) | money: exact decimals, never float |
# MAGIC | CustomerID | STRING | INT | read as float only because of nulls |
# MAGIC | Country | STRING | STRING | country names |
# MAGIC
# MAGIC Bronze stays all STRING as a faithful copy of the source (a bad value never breaks the load); the typed contract is enforced in silver.
# MAGIC
# MAGIC ## 4 — Load: raw file → bronze
# MAGIC
# MAGIC The **explicit schema** is the data contract with the source (informed by section 3). Bronze keeps the raw text, so all 8 columns are strings; real types are applied in silver. Two metadata columns record **when** each row was loaded and **from which file**. Writing with overwrite makes reruns safe: they replace the table, never duplicate rows.

# COMMAND ----------

# ✍ Load the Excel file into the bronze Delta table with an explicit schema.
# Complete:
#   1. the Spark type for a text column (an instance of the class imported in Setup)
#   2. the F function that returns the current date and time
#   3. the save mode that replaces the existing data

# Explicit schema: 8 source columns, all text in bronze
bronze_columns = ["InvoiceNo", "StockCode", "Description", "Quantity",
                  "InvoiceDate", "UnitPrice", "CustomerID", "Country"]
bronze_schema = StructType([StructField(c, ____, True) for c in bronze_columns])

# Read as text and turn pandas NaN into None, so Spark stores real NULLs
pdf = pd.read_excel(xlsx_path, dtype=str)
pdf = pdf.where(pd.notna(pdf), None)

# Spark DataFrame with the explicit schema (no inference) + lineage metadata columns
df = (
    spark.createDataFrame(pdf, schema=bronze_schema)
    .withColumn("_ingested_at", F.____())
    .withColumn("_source_file", F.lit(xlsx_path))
)

# Write the bronze Delta table (idempotent)
df.write.format("delta").mode("____").saveAsTable(bronze_table)
print(f"Written {bronze_table}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5 — Check bronze
# MAGIC
# MAGIC Bronze must hold exactly what the source has: **541,909 rows**. The same check in PySpark and in Spark SQL.

# COMMAND ----------

# ✍ Count rows in PySpark and in Spark SQL, and show a few rows.
# Complete:
#   1. the DataFrame method that returns the number of rows
#   2. the SQL aggregate that counts all rows

bronze_df = spark.table(bronze_table)

# PySpark
print(f"PySpark rows: {bronze_df.____():,} (expected 541,909)")

# Spark SQL (table name from the widget, so the query runs through spark.sql)
display(spark.sql(f"SELECT ____ AS row_count FROM {bronze_table}"))

# A few rows: raw text columns plus the two metadata columns
display(bronze_df.limit(5))

# COMMAND ----------

# MAGIC %md
# MAGIC **Expected:** both counts = **541,909**; every column is a string; `_ingested_at` and `_source_file` are filled on every row.
