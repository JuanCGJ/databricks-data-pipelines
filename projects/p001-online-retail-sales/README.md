# p001 · Online retail sales

## Project card

| | |
|---|---|
| **Problem** | A UK online gift shop wants to know how much it really sells: net revenue by month, by country and by product, without cancellations, returns or non-product lines (postage, fees, adjustments) inflating the numbers. |
| **Data** | [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) (UCI Machine Learning Repository): 541,909 invoice lines from 2010-12-01 to 2011-12-09, 8 columns, one file (~23 MB as `.xlsx`). License CC BY 4.0. |
| **Level** | Low |
| **Altered steps** | Step 3 Clean: the data is naturally dirty (cancelled invoices, negative quantities and prices, missing customer IDs and descriptions, exact duplicate lines, non-product stock codes). Extra: one-time setup of the Databricks CLI, dbt and GitHub CLI. |
| **Result** | Gold tables `pipelines.p001_gold.monthly_sales`, `sales_by_country` and `top_products`, built by dbt with tests; job `p001_pipeline`; one AI/BI Dashboard with revenue trends. |

## Objective

Build a first complete medallion pipeline (bronze → silver → gold) on Databricks Free Edition that turns raw invoice lines into reliable sales tables, and set up the local tools (Databricks CLI, dbt, GitHub CLI) used in every later project.

**Business questions.** A UK online gift retailer's sales team needs three answers, one gold table each:

1. How do sales evolve month by month, and is there seasonality? → `p001_gold.monthly_sales`
2. Which countries generate the most revenue outside the UK? → `p001_gold.sales_by_country`
3. Which products sell the most, and which get cancelled or returned the most? → `p001_gold.top_products`

## Architecture

```mermaid
flowchart LR
    A[UCI Online Retail<br/>online+retail.zip] -->|01_ingestion<br/>download| B[(UC Volume<br/>p001_bronze.raw_files)]
    B -->|01_ingestion<br/>PySpark| C[(bronze<br/>p001_bronze.sales_raw)]
    C -->|02_exploration<br/>Spark SQL| C
    C -->|03_cleaning<br/>PySpark + Spark SQL| D[(silver<br/>p001_silver.sales)]
    D -->|dbt tests| D
    D -->|dbt models| E[(gold<br/>p001_gold.*)]
    E --> F[AI/BI Dashboard]
    J[Lakeflow Job<br/>p001_pipeline<br/>code from main] -.runs.-> B & C & D & E
```

The job runs three tasks with no manual step: `01_ingestion` (download + bronze) → `03_cleaning` (silver) → `dbt build` (tests on silver, then gold and its tests). `02_exploration` is analysis only and is not in the job.

### Folder structure

Same path on GitHub, on the laptop (`D:\Proyectos\databricks-data-pipelines\projects\p001-online-retail-sales`) and in the Databricks Git folder. Files are added as the steps advance.

```
p001-online-retail-sales/
├── README.md              project card, steps, progress, results, learnings
├── setup.sql              Unity Catalog objects (catalog, schemas, volume), idempotent
├── notebooks/
│   ├── 01_ingestion       step 1 · PySpark: download source into the Volume + load bronze
│   ├── 02_exploration     step 2 · Spark SQL: profile the data (not a job task)
│   ├── 03_cleaning        step 3 · PySpark + Spark SQL: build silver
│   └── 99_showcase        final summary, committed with outputs
├── dbt/                   steps 4-5 · tests on silver + gold models
│   └── profiles.yml       local connection (ignored by Git)
├── jobs/
│   └── p001_pipeline.json step 6 · Lakeflow job exported as code
├── src/                   reusable Python functions (when needed)
├── tests/                 pytest for src/ (when needed)
├── data/
│   ├── README.md          source URL, license, Volume path, manual fallback
│   └── sample/            small sample only (never the full dataset)
└── evidence/              the few screenshots requested (usually 3)
```

## Stack

Databricks Free Edition (serverless, Unity Catalog, Delta Lake, Lakeflow Jobs, AI/BI Dashboards) · PySpark · Spark SQL · dbt (`dbt-databricks`, pinned in the root [`requirements.txt`](../../requirements.txt)) · Databricks CLI · Git + GitHub CLI · PowerShell · VS Code.

## Data

- **Source:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
- **Page:** https://archive.ics.uci.edu/dataset/352/online+retail
- **Download:** https://archive.ics.uci.edu/static/public/352/online+retail.zip (contains `Online Retail.xlsx`)
- **License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (free to use with attribution).
- **Columns:** `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`.
- **In the repo:** never the full file. `01_ingestion` downloads it from the source straight into the Volume; details and fallback in [`data/README.md`](data/README.md). Only a small sample in `data/sample/`.

## How to reproduce

Everything needed to run this project from zero is in the repo. The dataset is not: the pipeline downloads it from the source.

1. **One-time laptop setup:** [docs/setup.md](../../docs/setup.md) (Databricks CLI, GitHub CLI, repo `.venv` from `requirements.txt`, Git folder in the workspace).
2. **Unity Catalog objects:** run [`setup.sql`](setup.sql) in the Databricks SQL Editor (catalog `pipelines`, schemas `p001_bronze/silver/gold`, volume `raw_files`). Idempotent.
3. **Create and run the job:** `databricks jobs create --json @jobs/p001_pipeline.json`, then run `p001_pipeline`. It downloads the data, builds bronze and silver and runs `dbt build`, end to end. Nothing is uploaded by hand.
4. **Showcase:** open `notebooks/99_showcase` for the summary.

To develop or debug a single step, run its notebook interactively in the Git folder, or `dbt build` from PowerShell in `dbt/` (venv active, target `dev`).

Steps 3 and 4 are completed as the project advances.

## Steps

| # | Step | Where | Output |
|---|------|-------|--------|
| 1 | Ingest (extract + load, bronze) | 🌐 `notebooks/01_ingestion` (PySpark) | Source file in the Volume + `pipelines.p001_bronze.sales_raw` |
| 2 | Explore | 🌐 `notebooks/02_exploration` (Spark SQL) | List of data problems found |
| 3 | Clean (silver) | 🌐 `notebooks/03_cleaning` (PySpark + Spark SQL) | `pipelines.p001_silver.sales` |
| 4 | Validate | 💻 `dbt/` tests | Quality rules passing on silver (the job's quality gate) |
| 5 | Model (gold) | 💻 `dbt/` models | `pipelines.p001_gold.*` tables |
| 6 | Orchestrate & document | 🌐 Lakeflow Jobs + AI/BI Dashboard + `notebooks/99_showcase`, 💻 README + PR | Job `p001_pipeline` (Git source `main`, parameters, retries, failure email) exported to `jobs/p001_pipeline.json`, dashboard, showcase notebook with outputs, 3 screenshots |

Branches: `p001/00-setup`, `p001/01-ingestion`, `p001/02-exploration`, `p001/03-cleaning`, `p001/04-validation`, `p001/05-modeling`, `p001/06-orchestration`.

## Progress

- [x] P001.0 One-time setup
  - [x] Databricks CLI installed and authenticated (profile `DEFAULT`)
  - [x] GitHub CLI installed and authenticated
  - [x] Repo `.venv` + `dbt-databricks` installed (pinned in root `requirements.txt`)
  - [x] Default SQL warehouse: Serverless Starter
  - [x] Catalog, schemas and volume created ([`setup.sql`](setup.sql))
  - [x] Repo added as a Git folder in the workspace (`Home/databricks-data-pipelines`, branch `main`)
- [x] P001.1 Ingest: download the source into the Volume (idempotent, parameters), convert the `.xlsx` to CSV once, load bronze with an explicit schema + `_ingested_at` and `_source_file` (541,909 rows)
- [ ] P001.2 Explore
- [ ] P001.3 Clean (silver)
- [ ] P001.4 Validate (dbt tests)
- [ ] P001.5 Model (gold, dbt)
- [ ] P001.6 Orchestrate & document (job runs ingestion → cleaning → dbt build from `main`)
- [ ] Showcase notebook `99_showcase` run and committed with outputs

## Results

Full summary with tables and charts: [`notebooks/99_showcase`](notebooks/99_showcase.ipynb) _(added at the end of the project)_.

_Key numbers to be filled in at the end of the project._

## Learnings

- Download the source inside the pipeline, straight into the Volume, and skip each sub-step when its output already exists (idempotent extraction).
- Look at the raw source first (first rows, inferred schema, summary), then fix an explicit schema as the data contract.
- Keep bronze as an all-`STRING` faithful copy and apply real types in silver.
- Convert a slow single-machine format (Excel) to CSV once, and let Spark read the CSV.
- Write bronze with `overwrite` so reruns never duplicate rows; record `_ingested_at` and `_source_file` for lineage.

## Issues & solutions

| Issue | Solution |
|---|---|
| Creating the branch in the Databricks Git folder failed with "No Git credential configured". | Linked GitHub in Databricks (Settings → Linked accounts → Git integration) and installed the Databricks GitHub App on this repo. |
| Reading the `.xlsx` with pandas took ~40 s on every run (Excel is read on one machine). | Converted the `.xlsx` to `online_retail.csv` once inside the Volume (idempotent); Spark reads the CSV with the explicit schema in seconds. |
| `_ingested_at` held the file path (`F.lit(csv_path)` instead of `F.current_timestamp()`); found while preparing P001.2. After the fix, the rerun failed with `DELTA_FAILED_TO_MERGE_FIELDS` (the table had the column as STRING, the new run wrote TIMESTAMP). | Used `F.current_timestamp()` and added `.option("overwriteSchema", "true")` to the bronze write: a full reload replaces the table schema too. |

## Learning questions

_To be filled in as we go._

## Evidence

Only the screenshots requested during the project, in [`evidence/`](evidence/):

- `job_run.png`: a successful run of `p001_pipeline` (step 6).
- `dashboard.png`: the AI/BI Dashboard (step 6).
- `uc_lineage.png`: Unity Catalog lineage of a gold table (step 6).
