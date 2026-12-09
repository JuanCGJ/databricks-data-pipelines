# Databricks notebook source
# MAGIC %md
# MAGIC # 00_source_profiling · p001 Online retail sales
# MAGIC
# MAGIC **Before step 1 · Source profiling.** Look at the raw source before writing pipeline code: columns, types, nulls, ranges and odd values. The outcome is the **schema decision** at the end, the data contract that `01_ingestion` follows.
# MAGIC
# MAGIC Exploration only: **never a job task**. Type inference is fine here because we are only looking.
# MAGIC
# MAGIC | Section | What it does |
# MAGIC |---|---|
# MAGIC | 1 — Setup | Library, imports, paths |
# MAGIC | 2 — First look | Shape, inferred types, first rows |
# MAGIC | 3 — Nulls and distinct values | Gaps per column, keys vs categories |
# MAGIC | 4 — Key columns up close | Dates, negatives, IDs, cancellations |
# MAGIC | 5 — Databricks data profile | Built-in visual profile in Spark |
# MAGIC | 6 — Schema decision | Column → type, confirmed by you |
# MAGIC
# MAGIC Cells: **⚙ complete** (just run it) · **✍ to complete** (fill every `____`; the `Complete:` line in the cell header says what goes there).

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1 — Setup
# MAGIC
# MAGIC The source file is downloaded by `01_ingestion` (section 2). This notebook only reads it from the Volume.

# COMMAND ----------

# ⚙ Install the Excel engine for pandas (pinned version). %pip must stay alone in its cell
%pip install openpyxl==3.1.5 --quiet

# COMMAND ----------

# ⚙ Imports, parameter and path
import os  # check that the source file exists
import pandas as pd  # read and profile the .xlsx file

dbutils.widgets.text("catalog", "pipelines")
catalog = dbutils.widgets.get("catalog")
xlsx_path = f"/Volumes/{catalog}/p001_bronze/raw_files/Online Retail.xlsx"

# Stop early with a clear message if the file is missing
assert os.path.exists(xlsx_path), f"Missing {xlsx_path}: run section 2 of 01_ingestion first"
print(f"Source file: {xlsx_path}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2 — First look
# MAGIC
# MAGIC Let pandas guess the types: the guesses are clues, not decisions.

# COMMAND ----------

# ⚙ Read the file with inferred types; show shape, inferred dtypes and first rows
pdf = pd.read_excel(xlsx_path)

print(f"Shape: {pdf.shape[0]:,} rows x {pdf.shape[1]} columns\n")
print(pdf.dtypes)
display(pdf.head(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3 — Nulls and distinct values
# MAGIC
# MAGIC Nulls show which columns have gaps (and can't be a required key). Distinct counts separate **keys** (many values) from **categories** (few values).

# COMMAND ----------

# ✍ Count nulls and distinct values per column, plus a numeric summary.
# Complete:
#   1. the pandas method that marks each missing value as True (.sum() then counts them per column)
#   2. the pandas method that counts distinct values per column

profile = pd.DataFrame({
    "dtype": pdf.dtypes.astype(str),
    "nulls": pdf.____().sum(),
    "distinct": pdf.____(),
})
display(profile.reset_index().rename(columns={"index": "column"}))

# Numeric summary: count, mean, min, max and quartiles
display(pdf.describe().reset_index())

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4 — Key columns up close
# MAGIC
# MAGIC The facts that decide each column's type: real dates, negative numbers, IDs read as float, text codes.

# COMMAND ----------

# ⚙ Ranges and odd values of the columns that decide the schema
invoice_text = pdf["InvoiceNo"].astype(str)
stock_text = pdf["StockCode"].astype(str)

print(f"InvoiceDate  min={pdf['InvoiceDate'].min()}  max={pdf['InvoiceDate'].max()}  dtype={pdf['InvoiceDate'].dtype}")
print(f"Quantity     min={pdf['Quantity'].min()}  max={pdf['Quantity'].max()}  negatives={(pdf['Quantity'] < 0).sum():,}")
print(f"UnitPrice    min={pdf['UnitPrice'].min()}  max={pdf['UnitPrice'].max()}  zero={(pdf['UnitPrice'] == 0).sum():,}  negatives={(pdf['UnitPrice'] < 0).sum():,}")
print(f"CustomerID   dtype={pdf['CustomerID'].dtype}  sample={pdf['CustomerID'].dropna().head(3).tolist()}")
print(f"InvoiceNo    starting with 'C'={invoice_text.str.startswith('C').sum():,}  sample={invoice_text[invoice_text.str.startswith('C')].head(3).tolist()}")
print(f"StockCode    non-numeric sample={stock_text[~stock_text.str.isdigit()].unique()[:8].tolist()}")

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** `CustomerID` is float only because NaN can't live in an int column; a leading `C` in `InvoiceNo` marks a cancellation (so it is text); negative quantities and zero prices are business signals to handle in silver.
# MAGIC
# MAGIC ## 5 — Databricks data profile
# MAGIC
# MAGIC Databricks builds a visual profile (histograms, nulls, min/max) for any Spark result. Mixed text/number columns are cast to string first, keeping real nulls, so Spark accepts them. After running, click **+** next to the result table → **Data Profile**.

# COMMAND ----------

# ✍ Turn the pandas DataFrame into a Spark DataFrame and display it.
# Complete:
#   1. the SparkSession method that builds a Spark DataFrame from a pandas DataFrame

# Cast mixed object columns to string, keeping nulls as None
pdf_spark = pdf.copy()
for col_name in pdf_spark.select_dtypes(include="object").columns:
    pdf_spark[col_name] = pdf_spark[col_name].astype(str).where(pdf_spark[col_name].notna(), None)

sdf = spark.____(pdf_spark)
sdf.printSchema()
display(sdf)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6 — Schema decision
# MAGIC
# MAGIC Fill **Your decision** after reading the outputs above. `01_ingestion` follows it.
# MAGIC
# MAGIC Proposal: in production, **bronze keeps every column as STRING** (a faithful raw copy that never fails on a bad value) and **types are applied in silver**, where bad values can be caught and counted. This profiling decides the silver types.
# MAGIC
# MAGIC | Column | What the profiling shows | Bronze | Silver | Your decision |
# MAGIC |---|---|---|---|---|
# MAGIC | InvoiceNo | 6 digits, some start with `C` (cancellation) | STRING | STRING | |
# MAGIC | StockCode | mixed numbers and text (`85123A`, `POST`) | STRING | STRING | |
# MAGIC | Description | free text, has nulls | STRING | STRING | |
# MAGIC | Quantity | whole numbers, negatives on cancellations | STRING | INT | |
# MAGIC | InvoiceDate | real datetimes (date + time) | STRING | TIMESTAMP | |
# MAGIC | UnitPrice | decimals, some 0 and negatives | STRING | DECIMAL(10,3) | |
# MAGIC | CustomerID | float only because of nulls | STRING | INT | |
# MAGIC | Country | country names | STRING | STRING | |
