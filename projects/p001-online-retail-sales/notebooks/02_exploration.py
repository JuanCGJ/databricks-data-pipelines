# Databricks notebook source
# MAGIC %md
# MAGIC # 02_exploration · p001 Online retail sales
# MAGIC
# MAGIC **Step 2 · Explore.** Profile the bronze table `p001_bronze.sales_raw` (all columns STRING) and list every data problem that silver must fix. This notebook is analysis, not production: it is never a job task.
# MAGIC
# MAGIC ```
# MAGIC p001_bronze.sales_raw ──profile (Spark SQL + PySpark)──▶ findings table ──▶ rules for 03_cleaning (silver)
# MAGIC ```
# MAGIC
# MAGIC **Why we explore.** Gold must answer three business questions. Each check below protects at least one of them: a problem we miss here becomes a wrong number in a chart.
# MAGIC
# MAGIC | Business question (gold table) | Checks that protect it |
# MAGIC |---|---|
# MAGIC | Q1 Sales month by month, seasonality (`monthly_sales`) | Cancellations and adjustments (would inflate or cut revenue), negative quantities and zero prices, duplicates (double counting), dates that parse and the period covered (partial last month) |
# MAGIC | Q2 Revenue by country outside the UK (`sales_by_country`) | Odd country names (`Unspecified`, `EIRE`), missing CustomerID (counts for revenue, not for customers), cancellations and duplicates |
# MAGIC | Q3 Best-selling and most-cancelled products (`top_products`) | Non-product stock codes (postage and fees would top the ranking), descriptions with extra spaces or several names per code, cancellations (needed for the "most returned" side) |
# MAGIC
# MAGIC | Section | What it does |
# MAGIC |---|---|
# MAGIC | 1 — Setup | Imports, parameter, temp view over bronze |
# MAGIC | 2 — Overview | Row count, metadata columns, nulls per column |
# MAGIC | 3 — Invoices | Cancellations (`C` prefix) and other odd invoice numbers |
# MAGIC | 4 — Stock codes | Codes that are not products (postage, fees, adjustments) |
# MAGIC | 5 — Descriptions | Nulls, extra spaces, many descriptions per code |
# MAGIC | 6 — Quantities and prices | Text → number, negatives and zeros |
# MAGIC | 7 — Dates | Text → timestamp, range of dates |
# MAGIC | 8 — Customers and countries | Missing customers, odd country names |
# MAGIC | 9 — Duplicates | Rows repeated exactly |
# MAGIC | 10 — Findings → silver | All issues counted in one table + the rule each one becomes in step 3 |
# MAGIC
# MAGIC Cells: **⚙ complete** (just run it) · **✍ to complete** (fill every `____`; the `Complete:` line in the cell header says what goes there).

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1 — Setup
# MAGIC
# MAGIC A **temp view** named `sales_raw` points to the bronze table, so the SQL cells stay short and the catalog still comes from the widget. The view lives only in this notebook session and copies no data.

# COMMAND ----------

# ⚙ Imports, parameter and temp view over bronze
from pyspark.sql import functions as F  # column functions: col, trim, sum, count, ...

# Widget: catalog name (a job could override it; the default runs interactively)
dbutils.widgets.text("catalog", "pipelines")
catalog = dbutils.widgets.get("catalog")

# Bronze table and the 8 source columns (metadata columns start with "_")
bronze_table = f"{catalog}.p001_bronze.sales_raw"
df = spark.table(bronze_table)
source_columns = [c for c in df.columns if not c.startswith("_")]

# Temp view: lets %sql cells query bronze as "sales_raw"
df.createOrReplaceTempView("sales_raw")
print(f"bronze_table={bronze_table}\nsource_columns={source_columns}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2 — Overview
# MAGIC
# MAGIC First the size and the metadata columns: every row must have the load time and the source file. Then nulls per column, which tells us which fields silver can trust.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ Row count and metadata check: _ingested_at must parse as a timestamp, _source_file must be the CSV path
# MAGIC SELECT
# MAGIC   COUNT(*)                                        AS row_count,
# MAGIC   COUNT(DISTINCT _ingested_at)                    AS load_times,
# MAGIC   MIN(try_cast(_ingested_at AS TIMESTAMP))        AS ingested_at,
# MAGIC   COUNT(DISTINCT _source_file)                    AS source_files,
# MAGIC   MIN(_source_file)                               AS source_file
# MAGIC FROM sales_raw

# COMMAND ----------

# MAGIC %md
# MAGIC **Expected:** 541,909 rows, 1 load time with a real date and time in `ingested_at` (not null), 1 source file ending in `online_retail.csv`.

# COMMAND ----------

# ✍ Count the nulls in every source column with one PySpark expression.
# Complete:
#   1. the Column method that returns true when the value is null
#   2. the type to cast true/false into, so that sum() counts the trues

nulls_df = df.select([
    F.sum(F.col(c).____().cast("____")).alias(c)
    for c in source_columns
])
display(nulls_df)

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** `CustomerID` has many nulls (sales with no known customer) and `Description` has a few. The other columns should have 0.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3 — Invoices
# MAGIC
# MAGIC A normal invoice number has 6 digits. The source marks **cancellations** with a `C` in front. Any other letter is something we have not seen yet.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ✍ Group invoice numbers by their pattern: normal, cancellation, or other.
# MAGIC -- Complete:
# MAGIC --   1. the SQL operator that matches a text pattern with % as wildcard (cancellations start with C)
# MAGIC SELECT
# MAGIC   CASE
# MAGIC     WHEN InvoiceNo RLIKE '^[0-9]{6}$' THEN 'normal (6 digits)'
# MAGIC     WHEN InvoiceNo ____ 'C%'           THEN 'cancellation (C prefix)'
# MAGIC     ELSE 'other'
# MAGIC   END                         AS invoice_type,
# MAGIC   COUNT(*)                    AS row_count,
# MAGIC   COUNT(DISTINCT InvoiceNo)   AS invoices,
# MAGIC   MIN(InvoiceNo)              AS example
# MAGIC FROM sales_raw
# MAGIC GROUP BY 1
# MAGIC ORDER BY row_count DESC

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ Look at the "other" invoices: which prefix and what they contain
# MAGIC SELECT InvoiceNo, StockCode, Description, Quantity, UnitPrice, CustomerID
# MAGIC FROM sales_raw
# MAGIC WHERE NOT InvoiceNo RLIKE '^C?[0-9]{6}$'

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** about 9,000 cancellation rows (they are returns, not sales) and a handful of `A` invoices described as *Adjust bad debt* (accounting entries, not sales).

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4 — Stock codes
# MAGIC
# MAGIC A product code is 5 digits, sometimes followed by letters for a variant (`85123A`). Codes outside that pattern are usually **not products**: postage, bank charges, manual entries.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ Stock codes that do not match "5 digits + optional letters", with their description and row count
# MAGIC SELECT
# MAGIC   StockCode,
# MAGIC   MIN(Description) AS description,
# MAGIC   COUNT(*)         AS row_count
# MAGIC FROM sales_raw
# MAGIC WHERE NOT StockCode RLIKE '^[0-9]{5}[A-Za-z]*$'
# MAGIC GROUP BY StockCode
# MAGIC ORDER BY row_count DESC

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** `POST` and `DOT` (postage), `M` (manual), `BANK CHARGES`, `AMAZONFEE`, `D` (discount), `C2` (carriage), `CRUK` (commission). They are fees or adjustments, so product rankings in gold must exclude them.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5 — Descriptions
# MAGIC
# MAGIC Text from an operational system often has extra spaces and inconsistent names. Here we measure both.

# COMMAND ----------

# ✍ Count descriptions with spaces at the start or the end, and show a few examples.
# Complete:
#   1. the F function that removes spaces at both ends of a text
#   2. the comparison operator that is true when two values are different

desc_df = df.filter(F.col("Description").isNotNull())
padded_df = desc_df.filter(F.____(F.col("Description")) ____ F.col("Description"))

print(f"Descriptions with extra spaces: {padded_df.count():,} of {desc_df.count():,} rows")
display(padded_df.select("StockCode", F.concat(F.lit("["), "Description", F.lit("]")).alias("description_in_brackets")).limit(10))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ Stock codes with more than one description (same product, different text)
# MAGIC SELECT
# MAGIC   StockCode,
# MAGIC   COUNT(DISTINCT Description)                 AS descriptions,
# MAGIC   slice(collect_set(Description), 1, 4)       AS examples
# MAGIC FROM sales_raw
# MAGIC WHERE Description IS NOT NULL
# MAGIC GROUP BY StockCode
# MAGIC HAVING COUNT(DISTINCT Description) > 1
# MAGIC ORDER BY descriptions DESC
# MAGIC LIMIT 20

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** thousands of descriptions with a leading or trailing space (the brackets make them visible), and codes whose "descriptions" are warehouse notes such as `damaged`, `?` or `check`. Silver trims the text; gold takes one name per code.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6 — Quantities and prices
# MAGIC
# MAGIC In bronze these are text. `try_cast` converts to a number and returns **NULL instead of failing** when a value is not a number, so it shows how many values would break the silver types.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ✍ Convert Quantity to INT and UnitPrice to DECIMAL(10,3), then count bad, negative and zero values.
# MAGIC -- Complete:
# MAGIC --   1. the function that converts a value and returns NULL when it cannot (same in both lines)
# MAGIC WITH typed AS (
# MAGIC   SELECT
# MAGIC     InvoiceNo,
# MAGIC     ____(Quantity  AS INT)           AS quantity,
# MAGIC     ____(UnitPrice AS DECIMAL(10,3)) AS unit_price
# MAGIC   FROM sales_raw
# MAGIC )
# MAGIC SELECT
# MAGIC   COUNT_IF(quantity IS NULL)                                   AS quantity_not_a_number,
# MAGIC   COUNT_IF(quantity < 0)                                       AS quantity_negative,
# MAGIC   COUNT_IF(quantity < 0 AND InvoiceNo NOT LIKE 'C%')           AS quantity_negative_not_cancelled,
# MAGIC   COUNT_IF(quantity = 0)                                       AS quantity_zero,
# MAGIC   MIN(quantity)                                                AS quantity_min,
# MAGIC   MAX(quantity)                                                AS quantity_max,
# MAGIC   COUNT_IF(unit_price IS NULL)                                 AS price_not_a_number,
# MAGIC   COUNT_IF(unit_price < 0)                                     AS price_negative,
# MAGIC   COUNT_IF(unit_price = 0)                                     AS price_zero,
# MAGIC   MIN(unit_price)                                              AS price_min,
# MAGIC   MAX(unit_price)                                              AS price_max
# MAGIC FROM typed

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** 0 values that are not numbers (the types are safe). About 10,000 negative quantities: most are cancellations, but some are not (stock write-offs with price 0). About 2,500 rows with price 0 and 2 with a negative price (the bad-debt adjustments). The extreme min/max quantities (±80,995) are an order and its cancellation.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7 — Dates
# MAGIC
# MAGIC `InvoiceDate` is text like `2010-12-01 08:26:00`. `try_to_timestamp` with an explicit format checks that **every** value parses, and the range tells us which period the data covers.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ Parse InvoiceDate with an explicit format; count failures and show the range and rows per month
# MAGIC WITH dated AS (
# MAGIC   SELECT try_to_timestamp(InvoiceDate, 'yyyy-MM-dd HH:mm:ss') AS invoice_ts
# MAGIC   FROM sales_raw
# MAGIC )
# MAGIC SELECT
# MAGIC   COUNT_IF(invoice_ts IS NULL)                   AS not_parsed,
# MAGIC   MIN(invoice_ts)                                AS first_invoice,
# MAGIC   MAX(invoice_ts)                                AS last_invoice,
# MAGIC   COUNT(DISTINCT date_trunc('MONTH', invoice_ts)) AS months
# MAGIC FROM dated

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** `not_parsed` = 0, data from 2010-12-01 to 2011-12-09 (13 months). December 2011 has only 9 days, so gold monthly charts must say it is a partial month.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8 — Customers and countries

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ Customers: how many distinct, how many rows without customer, and whether the IDs are clean integers
# MAGIC SELECT
# MAGIC   COUNT(DISTINCT CustomerID)                                     AS customers,
# MAGIC   COUNT_IF(CustomerID IS NULL)                                   AS rows_without_customer,
# MAGIC   ROUND(100 * COUNT_IF(CustomerID IS NULL) / COUNT(*), 1)        AS pct_without_customer,
# MAGIC   COUNT_IF(CustomerID IS NOT NULL AND try_cast(CustomerID AS INT) IS NULL) AS ids_not_integer
# MAGIC FROM sales_raw

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ Rows per country (look for names that are not real countries)
# MAGIC SELECT Country, COUNT(*) AS row_count, COUNT(DISTINCT CustomerID) AS customers
# MAGIC FROM sales_raw
# MAGIC GROUP BY Country
# MAGIC ORDER BY row_count DESC

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** about 25% of rows have no customer: they are real sales (they count for revenue) but cannot be used for customer analysis. The UK has ~90% of the rows. `Unspecified` and `European Community` are not countries, and Ireland appears as `EIRE`.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 9 — Duplicates
# MAGIC
# MAGIC A row repeated with **all 8 source columns equal** is almost certainly a double entry. We count them by comparing the row count before and after removing duplicates.

# COMMAND ----------

# ✍ Count rows that are exact duplicates over the 8 source columns.
# Complete:
#   1. the DataFrame method that keeps one row per distinct combination of the given columns

total_rows = df.count()
distinct_rows = df.____(source_columns).count()

print(f"Total rows:      {total_rows:,}")
print(f"Distinct rows:   {distinct_rows:,}")
print(f"Duplicate rows:  {total_rows - distinct_rows:,}")

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ The same in Spark SQL: groups of identical rows, largest first
# MAGIC SELECT InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country,
# MAGIC        COUNT(*) AS copies
# MAGIC FROM sales_raw
# MAGIC GROUP BY ALL
# MAGIC HAVING COUNT(*) > 1
# MAGIC ORDER BY copies DESC
# MAGIC LIMIT 10

# COMMAND ----------

# MAGIC %md
# MAGIC **What to look for:** about 5,000 duplicate rows. Silver keeps one copy of each.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 10 — Findings → silver
# MAGIC
# MAGIC Every issue counted in **one query**, so the numbers can be compared at a glance. This is the input to step 3: each row becomes a rule in `03_cleaning`.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⚙ One row per issue: count everything in one pass over bronze, then turn the columns into rows with stack()
# MAGIC WITH t AS (
# MAGIC   SELECT *,
# MAGIC     try_cast(Quantity AS INT)            AS qty,    -- new names: column names ignore case, so quantity = Quantity
# MAGIC     try_cast(UnitPrice AS DECIMAL(10,3)) AS price
# MAGIC   FROM sales_raw
# MAGIC ),
# MAGIC counts AS (
# MAGIC   SELECT
# MAGIC     COUNT(*)                                                              AS total_rows,
# MAGIC     COUNT_IF(InvoiceNo LIKE 'C%')                                         AS c1,
# MAGIC     COUNT_IF(InvoiceNo LIKE 'A%')                                         AS c2,
# MAGIC     COUNT_IF(NOT StockCode RLIKE '^[0-9]{5}[A-Za-z]*$')                   AS c3,
# MAGIC     COUNT_IF(Description IS NULL)                                         AS c4,
# MAGIC     COUNT_IF(Description <> trim(Description))                            AS c5,
# MAGIC     COUNT_IF(qty < 0 AND InvoiceNo NOT LIKE 'C%')                    AS c6,
# MAGIC     COUNT_IF(price = 0)                                                   AS c7,
# MAGIC     COUNT_IF(price < 0)                                                   AS c8,
# MAGIC     COUNT_IF(CustomerID IS NULL)                                          AS c9,
# MAGIC     COUNT_IF(Country IN ('Unspecified', 'European Community'))            AS c10,
# MAGIC     COUNT_IF(try_to_timestamp(InvoiceDate, 'yyyy-MM-dd HH:mm:ss') IS NULL) AS c12
# MAGIC   FROM t
# MAGIC ),
# MAGIC dups AS (
# MAGIC   -- distinct rows over the 8 source columns (SELECT DISTINCT keeps rows with nulls, COUNT(DISTINCT a, b) would skip them)
# MAGIC   SELECT COUNT(*) AS distinct_rows
# MAGIC   FROM (SELECT DISTINCT InvoiceNo, StockCode, Description, Quantity,
# MAGIC                         InvoiceDate, UnitPrice, CustomerID, Country FROM sales_raw)
# MAGIC )
# MAGIC SELECT stack(12,
# MAGIC   1,  'Cancelled invoices (C prefix)',        c1,
# MAGIC   2,  'Adjustment invoices (A prefix)',       c2,
# MAGIC   3,  'Non-product stock codes',              c3,
# MAGIC   4,  'Description null',                     c4,
# MAGIC   5,  'Description with extra spaces',        c5,
# MAGIC   6,  'Negative quantity, not cancelled',     c6,
# MAGIC   7,  'Unit price zero',                      c7,
# MAGIC   8,  'Unit price negative',                  c8,
# MAGIC   9,  'CustomerID null',                      c9,
# MAGIC   10, 'Country not a real country',           c10,
# MAGIC   11, 'Exact duplicate rows (extra copies)',  total_rows - distinct_rows,
# MAGIC   12, 'InvoiceDate not parsed',               c12
# MAGIC ) AS (id, issue, affected_rows)
# MAGIC FROM counts CROSS JOIN dups

# COMMAND ----------

# MAGIC %md
# MAGIC **Decisions for step 3 (silver `p001_silver.sales`).** Silver keeps every real sale and cancellation with clean types; it flags instead of deleting when a row is still useful for some analysis. Gold decides what to include.
# MAGIC
# MAGIC | # | Issue | Rule in silver |
# MAGIC |---|---|---|
# MAGIC | 1 | Cancelled invoices (`C`) | Keep, add `is_cancelled` flag (returns are needed for net revenue) |
# MAGIC | 2 | Adjustment invoices (`A`) | Drop (accounting entries, not sales) |
# MAGIC | 3 | Non-product stock codes | Keep, add `is_product` flag (gold excludes them from product rankings) |
# MAGIC | 4 | Description null | Keep the row, description stays null |
# MAGIC | 5 | Description with extra spaces | `trim` |
# MAGIC | 6 | Negative quantity, not cancelled | Drop (stock write-offs, price 0, no sale) |
# MAGIC | 7 | Unit price zero | Drop (no revenue: free samples, write-offs) |
# MAGIC | 8 | Unit price negative | Dropped by rule 2 (they are the `A` invoices) |
# MAGIC | 9 | CustomerID null | Keep (real revenue); customer analysis filters them out |
# MAGIC | 10 | Country not a real country | Keep as is; gold shows them as their own group |
# MAGIC | 11 | Exact duplicate rows | Keep one copy (`dropDuplicates` on the 8 source columns) |
# MAGIC | 12 | InvoiceDate format | Parse with `to_timestamp(..., 'yyyy-MM-dd HH:mm:ss')` (0 failures expected) |
# MAGIC
# MAGIC Types in silver (decided in step 1): `quantity INT`, `unit_price DECIMAL(10,3)`, `invoice_ts TIMESTAMP`, `customer_id INT`, the rest STRING, plus `revenue = quantity × unit_price`.
