# p001 · Online retail sales

## Business context

### Problem

A UK online gift shop (mostly wholesale customers) wants to know how much it **really** sells. Today the raw invoice lines mix sales with cancellations, returns, postage, fees and accounting adjustments, so any total taken straight from them is wrong. The sales team needs reliable net revenue by month, by country and by product.

### Business questions

| # | Question | Answered by |
|---|---|---|
| Q1 | How do sales evolve month by month, and is there seasonality? | `p001_gold.monthly_sales` |
| Q2 | Which countries generate the most revenue outside the UK? | `p001_gold.sales_by_country` |
| Q3 | Which products sell the most, and which get cancelled or returned the most? | `p001_gold.top_products` |

### Dataset

[Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), UCI Machine Learning Repository (Chen, D., 2015, [doi:10.24432/C5BW33](https://doi.org/10.24432/C5BW33)). License [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). One `.xlsx` file (~23 MB) inside [`online+retail.zip`](https://archive.ics.uci.edu/static/public/352/online+retail.zip); never stored in the repo (`01_ingestion` downloads it into the Volume, details in [`data/README.md`](data/README.md)).

**One row = one product line of an invoice.** 541,909 rows, 2010-12-01 to 2011-12-09.

| Column | Meaning |
|---|---|
| `InvoiceNo` | Invoice number, 6 digits. A `C` in front marks a cancellation. |
| `StockCode` | Product code, 5 digits plus an optional variant letter. Other codes (`POST`, `M`, `BANK CHARGES`...) are not products. |
| `Description` | Product name. |
| `Quantity` | Units on the line. Negative on cancellations. |
| `InvoiceDate` | Date and time of the invoice. |
| `UnitPrice` | Price per unit, in pounds sterling (£). |
| `CustomerID` | 5-digit customer number. Missing on some lines. |
| `Country` | Country where the customer lives. |

### Scope

| | |
|---|---|
| **Level** | Low |
| **Altered steps** | Step 3 Clean: the data is naturally dirty (cancelled invoices, negative quantities and prices, missing customer IDs and descriptions, exact duplicate lines, non-product stock codes). Extra: one-time setup of the Databricks CLI, dbt and GitHub CLI. |
| **Result** | The three gold tables above, built by dbt with tests; job `p001_pipeline`; one AI/BI Dashboard that answers Q1–Q3. |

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
├── README.md              business context, steps, progress, results, learnings
├── setup.sql              Unity Catalog objects (catalog, schemas, volume), idempotent
├── notebooks/
│   ├── 01_ingestion       step 1 · PySpark: download source into the Volume + load bronze
│   ├── 02_exploration     step 2 · Spark SQL: profile the data (not a job task)
│   ├── 03_cleaning        step 3 · PySpark + Spark SQL: build silver
│   └── 99_showcase        final summary, committed with outputs
├── dbt/                   steps 4-5 · tests on silver + gold models
│   ├── dbt_project.yml    dbt config
│   ├── profiles.yml.example  connection template (copy to profiles.yml)
│   ├── profiles.yml       local connection (ignored by Git)
│   ├── models/            silver source + its generic tests, gold models (step 5)
│   └── tests/             singular tests: one SQL query per rule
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

## How to reproduce

Everything needed to run this project from zero is in the repo. The dataset is not: the pipeline downloads it from the source.

1. **One-time laptop setup:** [docs/setup.md](../../docs/setup.md) (Databricks CLI, GitHub CLI, repo `.venv` from `requirements.txt`, Git folder in the workspace).
2. **Unity Catalog objects:** run [`setup.sql`](setup.sql) in the Databricks SQL Editor (catalog `pipelines`, schemas `p001_bronze/silver/gold`, volume `raw_files`). Idempotent.
3. **Create and run the job:** `databricks jobs create --json @jobs/p001_pipeline.json`, then run `p001_pipeline`. It downloads the data, builds bronze and silver and runs `dbt build`, end to end. Nothing is uploaded by hand.
4. **Showcase:** open `notebooks/99_showcase` for the summary.

To develop or debug a single step, run its notebook interactively in the Git folder, or `dbt build` from PowerShell in `dbt/` (venv active, target `dev`). dbt needs a local `profiles.yml` first: copy `profiles.yml.example` and fill in the two values ([docs/setup.md](../../docs/setup.md), section 4).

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
- [x] P001.2 Explore: profile bronze (Spark SQL + PySpark) and count 12 data issues in one findings table, each with its silver rule; business context (problem, Q1–Q3, dataset) added first
- [x] P001.3 Clean (silver): typed + trimmed columns (PySpark), filter rules and `is_cancelled` / `is_product` flags (Spark SQL), dedupe and overwrite `p001_silver.sales`, checks in PySpark + Spark SQL
- [x] P001.4 Validate: dbt project connected with browser login (OAuth), 14 tests on silver (9 not-null checks, 5 SQL rules): 13 pass, 1 warns (132,564 rows without `customer_id`, kept on purpose)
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
- Write the business problem and questions before touching data; every check and table must serve one of them.
- Profile text columns with `try_cast` / `try_to_timestamp` before typing them: the NULLs show how many values would break.
- Use `LIKE` for simple prefixes and `RLIKE` for exact formats (`^[0-9]{6}$`).
- Count duplicates over the full row with `SELECT DISTINCT`, not `COUNT(DISTINCT a, b)`, which skips rows with NULLs.
- Summarize all findings in one query (`stack`) and turn each one into a silver rule: drop, flag or fix.
- Write a dbt test as a query that returns the bad rows: 0 rows means the rule holds.
- Use `severity: warn` for a known, accepted issue and `error` for a rule that must stop the pipeline.
- Test the row count too: every other test passes on an empty table.

## Issues & solutions

| Issue | Solution |
|---|---|
| Creating the branch in the Databricks Git folder failed with "No Git credential configured". | Linked GitHub in Databricks (Settings → Linked accounts → Git integration) and installed the Databricks GitHub App on this repo. |
| Reading the `.xlsx` with pandas took ~40 s on every run (Excel is read on one machine). | Converted the `.xlsx` to `online_retail.csv` once inside the Volume (idempotent); Spark reads the CSV with the explicit schema in seconds. |
| `_ingested_at` held the file path (`F.lit(csv_path)` instead of `F.current_timestamp()`); found while preparing P001.2. After the fix, the rerun failed with `DELTA_FAILED_TO_MERGE_FIELDS` (the table had the column as STRING, the new run wrote TIMESTAMP). | Used `F.current_timestamp()` and added `.option("overwriteSchema", "true")` to the bronze write: a full reload replaces the table schema too. |
| The invoice-pattern check put cancellations under "other": the blank used `=` with `'C%'`, which compares the literal text. | Used `LIKE 'C%'`: `%` is a wildcard only with `LIKE`. |
| `spark.table("bronze_table")` failed: table not found. | The quotes made it a literal name; pass the variable: `spark.table(bronze_table)`. |
| The flag columns failed on `CASE` syntax. | A condition is already a boolean: `invoice_no LIKE 'C%' AS is_cancelled` (a full `CASE WHEN ... THEN TRUE ELSE FALSE END` also works). |
| The `WHERE` used a column alias from the same `SELECT` (`is_cancelled`) and failed. | `WHERE` runs before the `SELECT` list, so aliases don't exist yet; repeat the condition. |
| `invoice_no LIKE 'C%' = False` failed with a cast error. | Operator precedence: `'C%' = False` was evaluated first. Use `invoice_no NOT LIKE 'C%'`. |
| Review: `trim` landed on `Quantity` instead of `Description`, so silver kept padded descriptions. | Moved `F.trim` to `Description` and reran `03_cleaning`. A dbt test now checks it on every run. |
| `dbt parse` failed: "test definition dictionary must have exactly one key". `config` was at the same level as `not_null` in the YAML. | Indented `config` two levels under `not_null:`, because it belongs to that test. |
| `assert_sales_row_count` failed with `PARSE_SYNTAX_ERROR` near `.`: there was a comma after the last column, before `FROM`. | Removed the comma. The error points to the line after the real mistake. |

## Learning questions

_To be filled in as we go._

## Evidence

Only the screenshots requested during the project, in [`evidence/`](evidence/):

- `job_run.png`: a successful run of `p001_pipeline` (step 6).
- `dashboard.png`: the AI/BI Dashboard (step 6).
- `uc_lineage.png`: Unity Catalog lineage of a gold table (step 6).
