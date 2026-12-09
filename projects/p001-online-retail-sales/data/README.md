# p001 · Data

The dataset is **not** stored in this repo, and it does not go through the laptop either. The `01_ingestion` notebook downloads it from the original source straight into a Unity Catalog Volume, like a real extraction job.

## Source and license

- **Dataset:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
- **Page:** https://archive.ics.uci.edu/dataset/352/online+retail
- **Source URL (used by the pipeline):** https://archive.ics.uci.edu/static/public/352/online+retail.zip
- **License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): free to use with attribution.
- **Reachable from Free Edition:** yes (serverless got HTTP 200 from `archive.ics.uci.edu`, 2026-12-05).

## What to expect

| | |
|---|---|
| Downloaded file | `online+retail.zip` |
| File inside | `Online Retail.xlsx` (~23 MB) |
| Rows | 541,909 invoice lines (2010-12-01 to 2011-12-09) |
| Columns (8) | `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country` |

## Where it lands

```
/Volumes/pipelines/p001_bronze/raw_files/
  online_retail.zip       downloaded from the source
  Online Retail.xlsx      unzipped in the Volume
  online_retail.csv       converted once from the .xlsx (all columns as text)
```

The Volume must exist first: run [`../setup.sql`](../setup.sql).

## How extraction works (step P001.1)

The logic lives in `notebooks/01_ingestion` (written in step 1):

1. If the file is not in the Volume yet (or a `force` flag is set), download the zip from the source URL into the Volume.
2. Unzip it inside the Volume.
3. Convert the `.xlsx` to `online_retail.csv` **once**, inside the Volume (pandas + `openpyxl`, every column as text, UTF-8; in the job `openpyxl` is declared in the task's serverless environment). Reading Excel is slow and single-machine (~40 s); after this, Spark reads the CSV in seconds.
4. Read the CSV with Spark and an **explicit schema** (all columns `STRING`), add `_ingested_at` and `_source_file`, and **overwrite** `pipelines.p001_bronze.sales_raw`.

Parameters (notebook widgets, passed by the job): `catalog` (default `pipelines`), `source_url` (the URL above) and `force` (default `false`). No path is hard-coded twice.

Running it again does not download or convert the file twice and does not duplicate rows (overwrite). The Lakeflow job runs the same notebook as its first task, with retries, so extraction is part of the pipeline.

## Fallback (only if the source is blocked)

If Databricks cannot reach the source (Free Edition limits outbound internet), download the zip into a temporary folder on `D:` (never `C:`), upload it and delete the local copy. The notebook then finds the file in the Volume and skips the download:

```powershell
databricks fs cp "online+retail.zip" dbfs:/Volumes/pipelines/p001_bronze/raw_files/
databricks fs ls dbfs:/Volumes/pipelines/p001_bronze/raw_files/
```

## Folders in the repo

```
data/
  README.md   this file
  sample/     small sample, a few hundred rows (tracked)
```
