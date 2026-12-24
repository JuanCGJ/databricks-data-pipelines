# Cheat sheet

Quick reference while filling the `____` blanks in the notebooks and dbt files. Organized by the 6-step flow; PySpark and Spark SQL side by side.

Official docs: [PySpark API](https://spark.apache.org/docs/latest/api/python/reference/index.html) · [Spark SQL reference](https://docs.databricks.com/en/sql/language-manual/index.html) · [pandas API](https://pandas.pydata.org/docs/reference/index.html)

---

## 0 — Setup

### §0.1 Install a library
Installs a Python package for this notebook only. Must be alone in its cell.
```python
%pip install openpyxl==3.1.5 --quiet
```

### §0.2 Imports
```python
import pandas as pd                                    # read Excel / quick profiling
from pyspark.sql import functions as F                 # column functions (F.col, F.lit, ...)
from pyspark.sql.types import StructType, StructField, StringType  # explicit schema
```

### §0.3 Widgets (job parameters)
Text boxes at the top of the notebook; a job overrides them.
| PySpark | Spark SQL |
|---|---|
| `dbutils.widgets.text("catalog", "pipelines")` | `CREATE WIDGET TEXT catalog DEFAULT 'pipelines'` |
| `catalog = dbutils.widgets.get("catalog")` | `SELECT * FROM IDENTIFIER(:catalog \|\| '.p001_bronze.sales_raw')` |

### §0.4 Paths and names
Unity Catalog: `catalog.schema.table` for tables, `/Volumes/catalog/schema/volume/file` for files.
```python
volume_path  = f"/Volumes/{catalog}/p001_bronze/raw_files"
bronze_table = f"{catalog}.p001_bronze.sales_raw"
```

---

## 1 — Ingest (extract + load to bronze)

### §1.1 Spark types
| Type (PySpark) | SQL name | Use for |
|---|---|---|
| `StringType()` | `STRING` | text, codes, all bronze columns |
| `IntegerType()` | `INT` | whole numbers |
| `LongType()` | `BIGINT` | large whole numbers |
| `DoubleType()` | `DOUBLE` | measurements (not money) |
| `DecimalType(10, 2)` | `DECIMAL(10,2)` | money, exact decimals |
| `DateType()` | `DATE` | date only |
| `TimestampType()` | `TIMESTAMP` | date + time |
| `BooleanType()` | `BOOLEAN` | true / false |

### §1.2 Explicit schema
The data contract with the source: fixed column names and types, no inference.
| PySpark | Spark SQL (DDL string) |
|---|---|
| `StructType([StructField("InvoiceNo", StringType(), True), ...])` | `"InvoiceNo STRING, Quantity INT, ..."` |

```python
# Same type for many columns: list comprehension
schema = StructType([StructField(c, StringType(), True) for c in columns])
```

### §1.3 Read files with a schema
| Format | PySpark | Spark SQL |
|---|---|---|
| CSV | `spark.read.schema(schema).option("header", True).csv(path)` | `SELECT * FROM read_files(path, format => 'csv', header => true, schema => 'a STRING, b INT')` |
| JSON | `spark.read.json(path, schema=schema)` | `SELECT * FROM read_files(path, format => 'json', schema => '...')` |
| Delta table | `spark.table("cat.sch.tbl")` | `SELECT * FROM cat.sch.tbl` |
| Excel | convert once to CSV: `pd.read_excel(path, dtype=str).to_csv(csv_path, index=False)` (or §1.4) | — (no native Excel reader) |

```python
# CSV options that matter
df = (
    spark.read.schema(schema)
    .option("header", True)   # first line = column names
    .option("escape", '"')    # quotes inside text written as "" (pandas, Excel)
    .csv(path)
)
# Quick look only, never in the pipeline: .option("inferSchema", True) instead of .schema(...)
```

### §1.4 pandas → Spark
Small data only (pandas runs on one machine). Turns a pandas DataFrame into a Spark DataFrame. Replace NaN with None first, so Spark stores NULL.
```python
pdf = pdf.where(pd.notna(pdf), None)
df = spark.createDataFrame(pdf, schema=schema)
```

### §1.5 Metadata (lineage) columns
Record when and from where each row was loaded.
| PySpark | Spark SQL |
|---|---|
| `df.withColumn("_ingested_at", F.current_timestamp())` | `SELECT *, current_timestamp() AS _ingested_at` |
| `df.withColumn("_source_file", F.lit(path))` | `SELECT *, 'path' AS _source_file` / `_metadata.file_path` with `read_files` |

### §1.6 Write a Delta table
`overwrite` replaces the data (idempotent reruns); `append` adds rows (can duplicate on rerun).
| PySpark | Spark SQL |
|---|---|
| `df.write.format("delta").mode("overwrite").saveAsTable(tbl)` | `CREATE OR REPLACE TABLE tbl AS SELECT ...` |
| `df.write.mode("append").saveAsTable(tbl)` | `INSERT INTO tbl SELECT ...` |
| `df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(tbl)` | `CREATE OR REPLACE TABLE tbl AS SELECT ...` (always replaces the schema) |

A column changed type? `overwrite` alone fails with `DELTA_FAILED_TO_MERGE_FIELDS`; add `overwriteSchema` on full reloads.

---

## 2 — Explore

### §2.1 Look at rows
| PySpark | Spark SQL | pandas |
|---|---|---|
| `display(df)` / `df.show(5)` | `SELECT * FROM tbl LIMIT 5` | `pdf.head(5)` |
| `df.printSchema()` | `DESCRIBE TABLE tbl` | `pdf.info()` |

### §2.2 Count rows
| PySpark | Spark SQL | pandas |
|---|---|---|
| `df.count()` | `SELECT COUNT(*) FROM tbl` | `len(pdf)` |

### §2.3 Summary statistics
| PySpark | Spark SQL | pandas |
|---|---|---|
| `display(df.describe())` / `df.summary()` | `SELECT MIN(x), MAX(x), AVG(x) FROM tbl` | `pdf.describe()` |

### §2.4 Nulls per column
| PySpark | Spark SQL | pandas |
|---|---|---|
| `df.select([F.sum(F.col(c).isNull().cast("int")).alias(c) for c in df.columns])` | `SELECT COUNT(*) - COUNT(col) AS nulls FROM tbl` | `pdf.isna().sum()` |

### §2.5 Distinct values
| PySpark | Spark SQL | pandas |
|---|---|---|
| `df.select("Country").distinct().count()` | `SELECT COUNT(DISTINCT Country) FROM tbl` | `pdf.nunique()` |
| `df.groupBy("Country").count().orderBy(F.desc("count"))` | `SELECT Country, COUNT(*) FROM tbl GROUP BY Country ORDER BY 2 DESC` | `pdf["Country"].value_counts()` |

### §2.6 Filter rows
| PySpark | Spark SQL |
|---|---|
| `df.filter(F.col("Quantity") < 0)` | `WHERE Quantity < 0` |
| `df.filter(F.col("InvoiceNo").startswith("C"))` | `WHERE InvoiceNo LIKE 'C%'` |

### §2.7 Run SQL from Python
Needed when the table name comes from a widget.
```python
display(spark.sql(f"SELECT COUNT(*) AS row_count FROM {bronze_table}"))
```

### §2.8 Temp view (query a DataFrame from SQL cells)
Session-only name for a DataFrame or table; copies no data. Lets `%sql` cells use a short name when the table name comes from a widget.
| PySpark | Spark SQL |
|---|---|
| `df.createOrReplaceTempView("sales_raw")` | `CREATE OR REPLACE TEMP VIEW sales_raw AS SELECT * FROM tbl` |

### §2.9 Count rows that meet a condition
| PySpark | Spark SQL |
|---|---|
| `F.sum(F.col("x").isNull().cast("int"))` | `COUNT_IF(x IS NULL)` |
| `F.count_if(F.col("Quantity") < 0)` | `COUNT_IF(Quantity < 0)` |

`COUNT` always counts **rows**, never columns; what goes inside decides which rows. Example: `x` has the 4 values `5, 5, -1, NULL`.
| PySpark | Spark SQL | Counts | Example |
|---|---|---|---|
| `F.count("*")` | `COUNT(*)` | all rows | 4 |
| `F.count("x")` | `COUNT(x)` | rows where `x` is not NULL | 3 |
| `F.countDistinct("x")` | `COUNT(DISTINCT x)` | different values, without NULL | 2 |
| `F.count_if(F.col("x") < 0)` | `COUNT_IF(x < 0)` | rows where the condition is true | 1 |

Trap: `COUNT(x < 0)` gives 3, not 1. `false` is not NULL, so it is counted too.

### §2.10 Text patterns
`LIKE` uses `%` (any text) and `_` (one character); `RLIKE` uses a regular expression.
| PySpark | Spark SQL | Matches |
|---|---|---|
| `F.col("InvoiceNo").like("C%")` | `InvoiceNo LIKE 'C%'` | starts with C |
| `F.col("InvoiceNo").rlike("^[0-9]{6}$")` | `InvoiceNo RLIKE '^[0-9]{6}$'` | exactly 6 digits |
| `F.col("StockCode").rlike("^[0-9]{5}[A-Za-z]*$")` | `StockCode RLIKE '^[0-9]{5}[A-Za-z]*$'` | 5 digits + optional letters |
| `F.trim(c) != c` | `trim(c) <> c` | spaces at the start or the end |

Regular expression symbols. `?`, `*`, `+` and `{n}` say how many times the item **just before** them repeats.
| Symbol | Meaning | Example |
|---|---|---|
| `^` / `$` | start / end of the text | `^C` starts with C |
| `[0-9]` / `[A-Za-z]` | one digit / one letter | `[0-9]` matches `7` |
| `{6}` | exactly 6 times | `[0-9]{6}` matches `536365` |
| `?` | 0 or 1 time (optional) | `^C?[0-9]{6}$` matches `536365` and `C536365` |
| `*` | 0 or more times | `^[0-9]{5}[A-Za-z]*$` matches `85123`, `85123A` and `85123AB` |
| `+` | 1 or more times | `^[0-9]{5}[A-Za-z]+$` matches `85123A`, not `85123` |

Without `^` and `$`, `RLIKE` is true if any part of the text matches. In `LIKE`, `*` and `?` are normal characters: use `%` and `_`.

### §2.11 Safe conversion of text (profile before typing)
`try_` functions return NULL instead of failing, so counting the NULLs shows how many values would break a type.
| PySpark | Spark SQL |
|---|---|
| `F.col("Quantity").try_cast("int")` | `try_cast(Quantity AS INT)` |
| `F.try_to_timestamp("InvoiceDate", F.lit("yyyy-MM-dd HH:mm:ss"))` | `try_to_timestamp(InvoiceDate, 'yyyy-MM-dd HH:mm:ss')` |

### §2.12 Exact duplicates
| PySpark | Spark SQL |
|---|---|
| `df.count() - df.dropDuplicates(cols).count()` | `SELECT cols, COUNT(*) FROM tbl GROUP BY ALL HAVING COUNT(*) > 1` |

`COUNT(DISTINCT a, b)` skips rows where any column is NULL; to count distinct full rows use `SELECT COUNT(*) FROM (SELECT DISTINCT a, b FROM tbl)`.

### §2.13 Many counts as rows (findings table)
Compute all counts in one pass, then turn the columns into rows.
```sql
SELECT stack(2, 'nulls', c1, 'negatives', c2) AS (issue, affected_rows)
FROM (SELECT COUNT_IF(x IS NULL) AS c1, COUNT_IF(x < 0) AS c2 FROM tbl)
```

---

## 3 — Clean (silver)

### §3.1 Rename and cast in one select
A plain `cast` **fails** on a bad value (ANSI mode on serverless): use it in silver, where a broken contract must stop the pipeline. `try_cast` (§2.11) is for profiling.
| PySpark | Spark SQL |
|---|---|
| `F.col("Amount").cast("int").alias("amount")` | `CAST(Amount AS INT) AS amount` |
| `F.col("Price").cast("decimal(10,2)").alias("price")` | `CAST(Price AS DECIMAL(10,2)) AS price` |
| `F.col("Code").alias("code")` | `Code AS code` |

`df.select(col1, col2, ...)` keeps only the columns listed, in that order.

### §3.2 Clean text and parse dates
| PySpark | Spark SQL |
|---|---|
| `F.trim("Name").alias("name")` | `trim(Name) AS name` |
| `F.to_timestamp("Created", "yyyy-MM-dd HH:mm:ss").alias("created_at")` | `to_timestamp(Created, 'yyyy-MM-dd HH:mm:ss') AS created_at` |
| `F.to_date("Day", "yyyy-MM-dd")` | `to_date(Day, 'yyyy-MM-dd')` |

### §3.3 Flag columns (boolean)
A condition is already a boolean: no `CASE WHEN` needed.
| PySpark | Spark SQL |
|---|---|
| `df.withColumn("is_refund", F.col("order_id").like("R%"))` | `order_id LIKE 'R%' AS is_refund` |
| `df.withColumn("is_valid_code", F.col("code").rlike("^[0-9]{4}$"))` | `code RLIKE '^[0-9]{4}$' AS is_valid_code` |

### §3.4 Drop rows with several rules
Write each rule as "what to **keep**" and join them with `AND`. To drop rows where two things are true together, negate the pair: `NOT (a AND b)`.
| PySpark | Spark SQL |
|---|---|
| `df.filter(~F.col("id").like("X%"))` | `WHERE id NOT LIKE 'X%'` |
| `df.filter((F.col("qty") != 0) & (F.col("price") > 0))` | `WHERE qty <> 0 AND price > 0` |
| `df.filter(~((F.col("qty") < 0) & ~F.col("id").like("R%")))` | `WHERE NOT (qty < 0 AND id NOT LIKE 'R%')` |

In PySpark use `&` `|` `~` (not `and` `or` `not`) and wrap each condition in parentheses.

### §3.5 Switch between PySpark and SQL
| From | To | Code |
|---|---|---|
| DataFrame | SQL | `df.createOrReplaceTempView("my_view")` then `%sql SELECT ... FROM my_view` |
| SQL query | DataFrame | `CREATE OR REPLACE TEMP VIEW my_view AS SELECT ...` then `spark.table("my_view")` |

### §3.6 Remove duplicates on chosen columns
| PySpark | Spark SQL |
|---|---|
| `df.dropDuplicates(["a", "b", "c"])` | `SELECT DISTINCT a, b, c FROM tbl` (keeps only those columns) |

`dropDuplicates(cols)` keeps one full row per combination of `cols`; the other columns come from that kept row.

### §3.7 Write a table (idempotent)
| PySpark | Spark SQL |
|---|---|
| `df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("cat.sch.tbl")` | `CREATE OR REPLACE TABLE cat.sch.tbl AS SELECT ...` |

Overwrite replaces the table on every run, so a rerun never duplicates rows. Delta is the default format on Databricks.

### §3.8 Table name from a widget in a `%sql` cell
`:name` reads the widget; `IDENTIFIER()` turns a string into a table name.
```sql
SELECT COUNT(*) FROM IDENTIFIER(:catalog || '.my_schema.my_table')
```

### §3.9 Before/after counts
| PySpark | Spark SQL |
|---|---|
| `spark.table(t).count()` | `SELECT COUNT(*) FROM t` |
| `F.count_if(F.col("flag"))` / `F.count_if(~F.col("flag"))` | `COUNT_IF(flag)` / `COUNT_IF(NOT flag)` |

## 4 — Validate

dbt turns quality rules into queries that look for **bad rows**. 0 bad rows = the test passes.

### §4.1 Name a table in dbt
A source is declared once in a `.yml` file and used by name in every query. dbt replaces it with the full table name.
| dbt | Becomes |
|---|---|
| `SELECT * FROM {{ source('raw', 'orders') }}` | `SELECT * FROM my_catalog.raw_schema.orders` |

### §4.2 Generic tests (YAML)
Ready-made rules, written under a column. YAML is strict: use spaces, never tabs, and line up each `- name` with the one above.
```yaml
columns:
  - name: order_id
    data_tests:
      - not_null
      - unique
  - name: status
    data_tests:
      - accepted_values:
          arguments:
            values: ['open', 'closed']
```
| Test | Fails when | Same check in Spark SQL |
|---|---|---|
| `not_null` | the column has a NULL | `WHERE x IS NULL` |
| `unique` | a value appears twice | `GROUP BY x HAVING COUNT(*) > 1` |
| `accepted_values` | a value is not in the list | `WHERE x NOT IN (...)` |
| `relationships` | a value does not exist in another table | `LEFT JOIN ... WHERE other.id IS NULL` |

### §4.3 Severity: stop or only warn
`error` (default) stops the pipeline. `warn` reports the rows and continues: use it for a known, accepted issue.
```yaml
  - name: phone
    data_tests:
      - not_null:
          config:
            severity: warn
```
`config` goes **inside** the test: `not_null:` ends with a colon and `config:` is indented under it. At the same level, dbt fails with "must have exactly one key".

### §4.4 Singular tests (SQL file in `tests/`)
One file = one query that returns the **bad** rows. No `;` at the end. In cleaning you write what to keep; here you write what is wrong, so negate the good rule or join the bad cases with `OR`.
```sql
SELECT *
FROM {{ source('raw', 'orders') }}
WHERE code NOT RLIKE '^X?[0-9]{4}$'          -- ? = the character before it is optional
   OR (is_refund AND amount > 0)             -- parentheses around each combined rule
   OR (NOT is_refund AND amount < 0)
```

### §4.5 Find duplicates
`GROUP BY` puts NULLs in the same group, so rows with NULLs are compared too.
| PySpark | Spark SQL |
|---|---|
| `df.groupBy("a", "b").count().filter(F.col("count") > 1)` | `SELECT a, b, COUNT(*) AS n FROM tbl GROUP BY a, b HAVING COUNT(*) > 1` |

### §4.6 Test a total
`HAVING` filters after the aggregation; without `GROUP BY` the whole table is one group. The query returns one row only when the total is wrong.
```sql
SELECT SUM(amount) AS total FROM tbl HAVING SUM(amount) < 1000
```

### §4.7 dbt commands
Run them from the project's `dbt/` folder with the `.venv` active.
| Command | What it does |
|---|---|
| `dbt debug` | checks the config files and the connection |
| `dbt parse` | checks that the YAML and Jinja are valid, without running queries |
| `dbt test` | runs all the tests |
| `dbt test --select assert_orders_valid` | runs one test (the file name without `.sql`) |
| `dbt build` | runs models and tests in order; a failed test skips what depends on it |

Last line of a run: `PASS` rule met · `WARN` bad rows, accepted · `ERROR` rule broken or query failed · `SKIP` not run. The compiled SQL of each test is in `target/compiled/`: paste it in the SQL Editor to see the bad rows.

Docs: [data tests](https://docs.getdbt.com/docs/build/data-tests) · [severity and other configs](https://docs.getdbt.com/reference/data-test-configs)

## 5 — Model (gold)
_Added when we reach this step._

## 6 — Orchestrate & document
_Added when we reach this step._
