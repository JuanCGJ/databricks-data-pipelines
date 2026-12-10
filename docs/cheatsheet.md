# Cheat sheet

Quick reference while filling the `____` blanks in the notebooks. Organized by the 6-step flow; PySpark and Spark SQL side by side.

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

### §2.10 Text patterns
`LIKE` uses `%` (any text) and `_` (one character); `RLIKE` uses a regular expression.
| PySpark | Spark SQL | Matches |
|---|---|---|
| `F.col("InvoiceNo").like("C%")` | `InvoiceNo LIKE 'C%'` | starts with C |
| `F.col("InvoiceNo").rlike("^[0-9]{6}$")` | `InvoiceNo RLIKE '^[0-9]{6}$'` | exactly 6 digits |
| `F.col("StockCode").rlike("^[0-9]{5}[A-Za-z]*$")` | `StockCode RLIKE '^[0-9]{5}[A-Za-z]*$'` | 5 digits + optional letters |
| `F.trim(c) != c` | `trim(c) <> c` | spaces at the start or the end |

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
_Added when we reach this step._

## 4 — Validate
_Added when we reach this step._

## 5 — Model (gold)
_Added when we reach this step._

## 6 — Orchestrate & document
_Added when we reach this step._
