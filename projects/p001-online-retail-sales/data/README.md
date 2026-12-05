# p001 · Data

The dataset is **not** stored in this repo (size and good practice). Download it from the official source and put it where the pipeline expects it.

## Source and license

- **Dataset:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
- **Page:** https://archive.ics.uci.edu/dataset/352/online+retail
- **Direct download:** https://archive.ics.uci.edu/static/public/352/online+retail.zip
- **License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): free to use with attribution.

## What to expect

| | |
|---|---|
| File in the zip | `Online Retail.xlsx` (~23 MB) |
| Rows | 541,909 invoice lines (2010-12-01 to 2011-12-09) |
| Columns (8) | `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country` |

## Steps

1. **Download** the zip from the link above.
2. **Unzip** it into this folder's `raw/` subfolder:
   `projects/p001-online-retail-sales/data/raw/Online Retail.xlsx`
3. **Convert to CSV:** open the file in Excel → *File* → *Save As* → type *CSV UTF-8 (Comma delimited)* → name `online_retail.csv`, same `raw/` folder.
   - Excel uses the Windows list separator: `,` in English settings, `;` in Spanish or other regional settings. Open the CSV in a text editor and note the delimiter: step 1 (ingestion) needs it.
4. **Upload to Databricks** (PowerShell, from the repo root, with the Databricks CLI authenticated, see [docs/setup.md](../../../docs/setup.md)):
   ```powershell
   databricks fs cp "projects/p001-online-retail-sales/data/raw/online_retail.csv" dbfs:/Volumes/pipelines/p001_bronze/raw_files/
   databricks fs ls dbfs:/Volumes/pipelines/p001_bronze/raw_files/
   ```
   Alternative in the web UI: *Catalog* → `pipelines` → `p001_bronze` → *Volumes* → `raw_files` → *Upload to this volume*.
   The volume must exist first: run [`../setup.sql`](../setup.sql).

Final location read by the pipeline:

```
/Volumes/pipelines/p001_bronze/raw_files/online_retail.csv
```

## Folders

```
data/
  README.md   this file (tracked)
  raw/        full dataset, local only (ignored by Git)
  sample/     small sample, a few hundred rows (tracked)
```

`raw/` is never committed: `.gitignore` excludes every `data/raw/` folder.
