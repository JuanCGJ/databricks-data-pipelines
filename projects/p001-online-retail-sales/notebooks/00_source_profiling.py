# Databricks notebook source
# MAGIC %md
# MAGIC # 00_source_profiling · p001 Online retail sales
# MAGIC
# MAGIC **Before step 1 · Source profiling (discovery).** Look at the raw source file before writing any pipeline code:
# MAGIC columns, types, nulls, ranges and odd values. The result is the **schema decision** at the end (the data contract that `01_ingestion` follows).
# MAGIC
# MAGIC Exploration only: this notebook is **never a job task**. Type inference is fine here because we are just looking.
# MAGIC
# MAGIC Cell types: **⚙ complete** (just run it) · **✍ to complete** (fill every `____`; the "Complete:" line in each block header says what goes there).

# COMMAND ----------

# ⚙ Install openpyxl: the Excel engine pandas needs to read .xlsx files (pinned version for reproducible runs)
%pip install openpyxl==3.1.5 --quiet

# COMMAND ----------

# ⚙ Restart Python so the freshly installed library can be imported
dbutils.library.restartPython()

# COMMAND ----------

# ⚙ Parameters and paths: same widget and Volume path as 01_ingestion
import os  # check that the source file exists

dbutils.widgets.text("catalog", "pipelines")
catalog = dbutils.widgets.get("catalog")

volume_path = f"/Volumes/{catalog}/p001_bronze/raw_files"
xlsx_path = f"{volume_path}/Online Retail.xlsx"

# The file is downloaded by 01_ingestion (download cell); stop early with a clear message if it is missing
assert os.path.exists(xlsx_path), f"Missing {xlsx_path}: run the download cell of 01_ingestion first"
print(f"Source file: {xlsx_path}")

# COMMAND ----------

# ⚙ Read the Excel file letting pandas infer the types, then show shape, column names and inferred dtypes
import pandas as pd  # read the .xlsx file and profile it

pdf = pd.read_excel(xlsx_path)

print(f"Shape: {pdf.shape[0]:,} rows x {pdf.shape[1]} columns\n")
print("Inferred dtypes:")
print(pdf.dtypes)

# COMMAND ----------

# ✍ First rows and nulls per column: what the data looks like and which columns have gaps.
# Complete: the pandas method that marks each missing value as True (then .sum() counts them per column).
display(pdf.head(10))

null_counts = pdf.____().sum()
print("Nulls per column:")
print(null_counts)

# COMMAND ----------

# ✍ Numeric summary and distinct values per column: ranges, suspicious minimums, and which columns look like keys or categories.
# Complete: the pandas method that counts distinct values per column.
display(pdf.describe().reset_index())

distinct_counts = pdf.____()
print("Distinct values per column:")
print(distinct_counts)

# COMMAND ----------

# ⚙ Key columns up close: the facts that decide each column's type
# InvoiceDate: real datetimes? which period?
print(f"InvoiceDate  min={pdf['InvoiceDate'].min()}  max={pdf['InvoiceDate'].max()}  dtype={pdf['InvoiceDate'].dtype}")

# Quantity and UnitPrice: negatives and zeros are business signals, not just numbers
print(f"Quantity     min={pdf['Quantity'].min()}  max={pdf['Quantity'].max()}  negatives={(pdf['Quantity'] < 0).sum():,}")
print(f"UnitPrice    min={pdf['UnitPrice'].min()}  max={pdf['UnitPrice'].max()}  zero={(pdf['UnitPrice'] == 0).sum():,}  negatives={(pdf['UnitPrice'] < 0).sum():,}")

# CustomerID: pandas reads it as float because NaN cannot live in an int column
print(f"CustomerID   dtype={pdf['CustomerID'].dtype}  sample={pdf['CustomerID'].dropna().head(3).tolist()}")

# InvoiceNo: a leading 'C' marks a cancellation, so the column is text, not a number
invoice_text = pdf["InvoiceNo"].astype(str)
print(f"InvoiceNo    starting with 'C'={invoice_text.str.startswith('C').sum():,}  sample={invoice_text[invoice_text.str.startswith('C')].head(3).tolist()}")

# StockCode: mixed numbers and text (e.g. 85123A, POST)
print(f"StockCode    non-numeric sample={pdf.loc[~pdf['StockCode'].astype(str).str.isdigit(), 'StockCode'].astype(str).unique()[:8].tolist()}")

# COMMAND ----------

# ✍ Same data in Spark, to use the built-in Databricks data profile (after running: click "+" next to the result table → Data Profile).
# Mixed text/number columns (object dtype) are cast to string first, keeping real nulls, so Spark accepts them.
# Complete: the SparkSession method that builds a Spark DataFrame from a pandas DataFrame.
pdf_spark = pdf.copy()
for col_name in pdf_spark.select_dtypes(include="object").columns:
    pdf_spark[col_name] = pdf_spark[col_name].astype(str).where(pdf_spark[col_name].notna(), None)

sdf = spark.____(pdf_spark)
sdf.printSchema()
display(sdf)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Schema decision
# MAGIC
# MAGIC Fill the **Your decision** column after looking at the outputs above, then send it back. `01_ingestion` will follow it.
# MAGIC
# MAGIC Proposal: in production, **bronze keeps every column as STRING** (raw copy of the source, never fails on a bad value) and **types are applied in silver**, where bad values can be caught and counted. The silver type is what this profiling decides.
# MAGIC
# MAGIC | Column | What the profiling shows | Proposed bronze | Proposed silver | Your decision |
# MAGIC |---|---|---|---|---|
# MAGIC | InvoiceNo | 6 digits, some start with `C` (cancellation) | STRING | STRING | |
# MAGIC | StockCode | mixed numbers and text (`85123A`, `POST`) | STRING | STRING | |
# MAGIC | Description | free text, has nulls | STRING | STRING | |
# MAGIC | Quantity | whole numbers, negatives on cancellations | STRING | INT | |
# MAGIC | InvoiceDate | real datetimes (date + time) | STRING | TIMESTAMP | |
# MAGIC | UnitPrice | decimals, some 0 and negatives | STRING | DECIMAL(10,3) | |
# MAGIC | CustomerID | read as float only because of nulls | STRING | INT | |
# MAGIC | Country | country names | STRING | STRING | |
