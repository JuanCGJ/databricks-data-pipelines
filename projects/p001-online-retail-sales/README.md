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

## Architecture

```mermaid
flowchart LR
    A[online_retail.csv<br/>laptop] -->|upload| B[(UC Volume<br/>p001_bronze.raw_files)]
    B -->|01_ingestion<br/>PySpark| C[(bronze<br/>p001_bronze.sales_raw)]
    C -->|02_exploration<br/>Spark SQL| C
    C -->|03_cleaning<br/>PySpark + Spark SQL| D[(silver<br/>p001_silver.sales)]
    D -->|dbt tests| D
    D -->|dbt models| E[(gold<br/>p001_gold.*)]
    E --> F[AI/BI Dashboard]
    J[Lakeflow Job<br/>p001_pipeline] -.runs.-> C & D & E
```

## Stack

Databricks Free Edition (serverless, Unity Catalog, Delta Lake, Lakeflow Jobs, AI/BI Dashboards) · PySpark · Spark SQL · dbt (`dbt-databricks`) · Databricks CLI · Git + GitHub CLI · PowerShell · VS Code.

## Data

- **Source:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
- **Page:** https://archive.ics.uci.edu/dataset/352/online+retail
- **Download:** https://archive.ics.uci.edu/static/public/352/online+retail.zip (contains `Online Retail.xlsx`)
- **License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (free to use with attribution).
- **Columns:** `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`.
- **In the repo:** never the full file. Download and placement instructions: [`data/README.md`](data/README.md). Only a small sample in `data/sample/`; the full file stays in `data/raw/`, which `.gitignore` excludes.

## How to reproduce

Everything needed to run this project from zero is in the repo, except the dataset (download link below).

1. **One-time laptop setup:** [docs/setup.md](../../docs/setup.md) (Databricks CLI, GitHub CLI, `.venv` + dbt, Git folder in the workspace).
2. **Unity Catalog objects:** run [`setup.sql`](setup.sql) in the Databricks SQL Editor (catalog `pipelines`, schemas `p001_bronze/silver/gold`, volume `raw_files`). Idempotent.
3. **Data:** download, convert and upload the file following [`data/README.md`](data/README.md). It must end up at `/Volumes/pipelines/p001_bronze/raw_files/online_retail.csv`.
4. **Notebooks** in Databricks, in order: `notebooks/01_ingestion` → `02_exploration` → `03_cleaning`.
5. **dbt** from PowerShell (venv active), in `projects/p001-online-retail-sales/dbt/`: `dbt run`, then `dbt test`.
6. **Job:** run `p001_pipeline` from `jobs/` (Lakeflow Jobs).
7. **Showcase:** open `notebooks/99_showcase` for the summary.

Steps 4 to 7 are filled in as the project advances.

## Steps

| # | Step | Where | Output |
|---|------|-------|--------|
| 1 | Ingest (bronze) | 🌐 `notebooks/01_ingestion` (PySpark) | `pipelines.p001_bronze.sales_raw` |
| 2 | Explore | 🌐 `notebooks/02_exploration` (Spark SQL) | List of data problems found |
| 3 | Clean (silver) | 🌐 `notebooks/03_cleaning` (PySpark + Spark SQL) | `pipelines.p001_silver.sales` |
| 4 | Validate | 💻 `dbt/` tests | Quality rules passing on silver |
| 5 | Model (gold) | 💻 `dbt/` models | `pipelines.p001_gold.*` tables |
| 6 | Orchestrate & document | 🌐 Lakeflow Jobs + AI/BI Dashboard + `notebooks/99_showcase`, 💻 README + PR | Job `p001_pipeline`, dashboard, showcase notebook with outputs, 3 screenshots |

Branches: `p001/00-setup`, `p001/01-ingestion`, `p001/02-exploration`, `p001/03-cleaning`, `p001/04-validation`, `p001/05-modeling`, `p001/06-orchestration`.

## Progress

- [ ] P001.0 One-time setup
  - [x] Databricks CLI installed and authenticated (profile `DEFAULT`)
  - [x] GitHub CLI installed and authenticated
  - [x] `.venv` + `dbt-databricks` installed
  - [x] Default SQL warehouse: Serverless Starter
  - [x] Catalog, schemas and volume created ([`setup.sql`](setup.sql))
  - [ ] Dataset downloaded, converted and uploaded to the volume ([`data/README.md`](data/README.md))
  - [ ] Repo added as a Git folder in the workspace
- [ ] P001.1 Ingest (bronze)
- [ ] P001.2 Explore
- [ ] P001.3 Clean (silver)
- [ ] P001.4 Validate (dbt tests)
- [ ] P001.5 Model (gold, dbt)
- [ ] P001.6 Orchestrate & document
- [ ] Showcase notebook `99_showcase` run and committed with outputs

## Results

Full summary with tables and charts: [`notebooks/99_showcase`](notebooks/99_showcase.ipynb) _(added at the end of the project)_.

_Key numbers to be filled in at the end of the project._

## Learnings

_To be filled in as we go._

## Issues & solutions

_Only real issues from this project._

## Learning questions

_To be filled in as we go._

## Evidence

Only the screenshots requested during the project, in [`evidence/`](evidence/):

- `job_run.png`: a successful run of `p001_pipeline` (step 6).
- `dashboard.png`: the AI/BI Dashboard (step 6).
- `uc_lineage.png`: Unity Catalog lineage of a gold table (step 6).
