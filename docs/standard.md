# Repo standard

Single document with the working method. It is adjusted as we go.

**Core idea:** every project is the same and **hybrid** from p001: I work with the Databricks web UI and the terminal open at the same time, like a real data team. Same stack every time; difficulty goes up by altering or "breaking" steps.

**Fixed rules**
- Every project uses **PySpark and Spark SQL**, never only one of them.
- **Git and dbt** are guided step by step, explaining each command, because they are the newest skills.
- Everything in the repo is written in English.
- **Realism first:** every design choice mirrors how a real company runs a production pipeline. If a step would be automated in a company, it is automated here. The UI is for exploring, debugging and monitoring, not for doing the work by hand.
- **Data never goes through the laptop.** The pipeline extracts it from the source.
- **The laptop never uses `C:`** beyond the base installs. Everything lives in `D:\Proyectos`.
- **[Cheat sheet](cheatsheet.md):** PySpark + Spark SQL reference by step, used while filling the notebook blanks.

## How it works

1. I say **"new project"**.
2. I get the project's **business context**, the first section of its README (written before any Volume or table exists; everything else starts from it):
   - **Problem:** who needs what, and why the raw data cannot answer it yet.
   - **Business questions:** 2 to 4 questions, each mapped to the gold table that answers it.
   - **Dataset:** source, license, what one row is, date range, size, and a short dictionary of the columns.
   - **Scope:** Level (Low, Medium or High), Altered steps (which steps get broken and how, see [table](#how-difficulty-is-altered)), Result (gold tables and dashboard at the end).
3. I approve it. Step 0 (`P001.0`) commits it to the project README before any setup.
4. I complete the 6 steps of the base flow.
5. I close the project: the guide drafts the `99_showcase` notebook, I run it once and commit it with outputs; full README, the few screenshots requested, PR to `main`.

## Base flow (6 steps)

| # | Step | Layer | Where | Language |
|---|------|-------|-------|----------|
| 1 | Ingest (extract + load) | bronze | 🌐 notebook | PySpark |
| 2 | Explore | — | 🌐 notebook | Spark SQL |
| 3 | Clean | silver | 🌐 notebook | PySpark + Spark SQL |
| 4 | Validate (quality rules) | silver | 💻 dbt tests | SQL |
| 5 | Model | gold | 💻 dbt models | SQL |
| 6 | Orchestrate and document | — | 🌐 Lakeflow Jobs + AI/BI Dashboard + `99_showcase` notebook, 💻 README and PR | — |

Steps 1 to 5 are **developed** interactively (notebooks in the web UI, dbt from the terminal). In **production** the Lakeflow job runs them end to end with no manual step:

```
01_ingestion  →  03_cleaning  →  dbt build (tests on silver, then gold models and their tests)
```

`02_exploration` is analysis, not production: it is never a job task.

## Two sides, always open

Data is always processed in Databricks; what changes is where I control it from.

**🌐 Databricks web UI**
- Explore data and write/debug notebooks (bronze → silver), inside the repo's Git folder.
- Check tables in Unity Catalog.
- Create the job (Lakeflow Jobs, formerly Workflows) and review its runs.
- Build the AI/BI Dashboard.

**💻 Terminal (PowerShell) + VS Code**
- Full Git cycle:
  1. `git pull` and create the step branch (`p001/03-cleaning`).
  2. After committing from the web UI: `git pull`, `git log`, `git diff`.
  3. README and evidence in VS Code; `git add`, `git commit`, `git push`.
  4. PR (`gh pr create` or on the GitHub website) and merge.
  5. `git checkout main`, `git pull` and delete the branch.
- Databricks CLI.
- Local dbt Core (`dbt-databricks`) for development: `dbt build` against Databricks (tests on silver, gold models, their tests). In production the job runs the same project with a [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt). If Free Edition does not allow the dbt task, it is written down in Issues & solutions and dbt runs from the terminal after the job.

**One-time setup (in p001):** install the Databricks CLI and GitHub CLI (`gh`); authenticate with `databricks auth login` and `gh auth login`. Credentials stay in local profiles (`~/.databrickscfg`, and the dbt `profiles.yml` inside each project, ignored by Git), never committed. See [Laptop setup](#laptop-setup).

## Laptop setup

Full commands, in order: **[docs/setup.md](setup.md)**. Rule: **never use `C:`** beyond the base installs already there (Python, Git, VS Code, Databricks CLI, GitHub CLI). Everything else lives in `D:\Proyectos`.

- **Repo** cloned in `D:\Proyectos\databricks-data-pipelines`.
- **One virtual environment for the whole repo**, at its root: `D:\Proyectos\databricks-data-pipelines\.venv`. Every project shares the same base tools, so they share one venv. Exception: a project that needs different tools (e.g. Airflow) gets its own `.venv` inside its folder.
- **Pinned dependencies:** the repo root has one `requirements.txt` (e.g. `dbt-databricks==1.13.1`). The venv is rebuilt from it with `pip install -r requirements.txt`, like any real team does.
- **No pip cache:** with the venv active, `pip config --site set global.no-cache-dir true` (saved inside `.venv`, so nothing is cached on `C:`).
- **Project config and documents inside the project:** the dbt `profiles.yml` sits in the project's `dbt/` folder (dbt reads it from the folder where it runs), not in `~/.dbt/`. Private files are gitignored.
- `.gitignore` already excludes `.venv`, `profiles.yml`, dbt `target/`, `logs/` and `.env`: none of them is ever committed.

## Reproducibility

Anyone who clones the repo must be able to run every project from zero, even though the data is never committed.

- **`data/README.md`** in every project (tracked): source URL and license, which file, expected size/rows/columns, the Volume path in Databricks and the manual fallback.
- **`setup.sql`** in every project: the Unity Catalog objects it needs (catalog, schemas, volume), idempotent (`IF NOT EXISTS`).
- **"How to reproduce"** section in every project README: prerequisites ([docs/setup.md](setup.md)) → `setup.sql` → notebooks in order (`01_ingestion` downloads the data) → dbt → job → showcase.
- **[docs/setup.md](setup.md):** one-time laptop setup shared by all projects.

## Data extraction (automated)

Data never goes through the laptop. Like in a real company, the pipeline extracts it from the source itself:

- **Step 1 Ingest = Extract + Load.** The `01_ingestion` notebook downloads the source file with Python straight into the project's Volume (`/Volumes/pipelines/pNNN_bronze/raw_files/`), unzips or converts it there if needed, and then loads the bronze table.
- **Idempotent:** if the file is already in the Volume, the download is skipped (unless a `force` flag is set). Running the notebook again never duplicates data.
- **Runs in the job:** because extraction is code, the Lakeflow job runs it too; nobody uploads files by hand.
- **Fallback** only when Free Edition cannot reach the source domain (outbound internet is limited): download into a temporary folder on `D:` (never `C:`), upload with `databricks fs cp <file> dbfs:/Volumes/pipelines/pNNN_bronze/raw_files/`, then delete the local copy.

## Production rules

Light, but the same rules a real data team follows. Each one is applied in the step where it appears.

| Rule | How |
|------|-----|
| **Everything runs in the job** | The Lakeflow job runs every production task (ingestion included). Running it twice gives the same result. |
| **Code from `main`** | Job tasks use **Git** as source ([docs](https://docs.databricks.com/aws/en/jobs/git)), branch `main`: production only runs reviewed, merged code, never a personal workspace copy. |
| **Parameters, not hard-coded values** | Notebooks read widgets (e.g. `catalog`, `source_url`, `force`) with sensible defaults; the job passes them as job parameters. Paths are built from the parameters in one place. |
| **Idempotent writes** | Full loads replace the table (`mode("overwrite")` / `CREATE OR REPLACE TABLE`); incremental loads use `MERGE`. Never a blind `append`. |
| **Bronze = source as it is + metadata** | No business logic in bronze; columns read as strings so a bad value never breaks the load; two extra columns: `_ingested_at` (load timestamp) and `_source_file` (file it came from). Types and cleaning go to silver. |
| **Quality gate** | `dbt build` runs the tests on silver before building gold: if a test fails, gold is not built and the job fails. |
| **Monitoring** | Email notification on job failure; retries on the ingestion task (sources can be flaky); an optional schedule, paused when the project closes to save Free Edition quota. |
| **Job as code** | The job definition is exported to `jobs/pNNN_pipeline.json` with the Databricks CLI and committed, so it can be recreated with `databricks jobs create --json @jobs/pNNN_pipeline.json`. (Asset Bundles are the next level, a High extra.) |
| **Dependencies declared** | Python libraries a task needs (e.g. `openpyxl`) are declared in the job's serverless environment, not installed by hand. |

**Dev vs prod.** Free Edition has one workspace, so the separation is by *where code runs*: **dev** is my step branch in the Git folder, run interactively, and dbt from the laptop (target `dev`); **prod** is the job, which runs `main`. The catalog is a parameter, so a separate `pipelines_dev` catalog can be added later (Medium extra) without touching code.

**Notebook format.** Pipeline notebooks are committed as source (no outputs, clean diffs in PRs). Only `99_showcase` is committed as `.ipynb` with outputs.

## Documentation as we go

Nothing is left for the end. Each command or piece of code lives in a file, never only in the chat:

| What | Where |
|------|-------|
| One-time laptop commands (CLI, gh, venv, dbt install) | `docs/setup.md` |
| Unity Catalog objects (catalog, schemas, volumes) | project `setup.sql` |
| Data source, Volume path and fallback | project `data/README.md` |
| Pipeline code | notebooks, `src/`, `dbt/`, `jobs/` |
| Progress, issues, learnings | project `README.md` |

At the close of every step:
- tick the step in the README **Progress** checklist;
- add any real problem to **Issues & solutions** and any lesson to **Learnings**;
- if a new one-time command or object was used, add it to `docs/setup.md` or `setup.sql`;
- commit it with the step's work.

## Free Edition limits

- Serverless compute only and one `2X-Small` SQL warehouse.
- Max 5 concurrent job tasks; one active pipeline per type.
- Outbound internet limited to trusted domains: some external APIs may not respond from Databricks.

## Why notebooks + dbt + Jobs first (and when Lakeflow pipelines)

> 📌 **Reminder:** Databricks makes an ETL look like one click (*Jobs & Pipelines* → *Create new*). We build it by hand first on purpose. The click-based options come later, as a planned extra.

![Jobs & Pipelines → Create new: Ingestion pipeline, ETL pipeline, Job](images/jobs-and-pipelines-create-new.png)

*The three options in* Jobs & Pipelines → Create new *(Free Edition, 2026-12-05).*

| Option | What it is | Fits this repo? |
|--------|------------|-----------------|
| **Ingestion pipeline** | [Lakeflow Connect](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/): managed connectors for SaaS apps (Salesforce, Workday...) and databases (SQL Server...), plus file uploads. | Not for downloading a file from a public URL, which is our step 1. Limited in Free Edition. Optional extra if a project ever has a supported source. |
| **ETL pipeline** | [Lakeflow Spark Declarative Pipelines](https://docs.databricks.com/aws/en/ldp/) (formerly DLT): I *declare* the bronze, silver and gold tables in SQL or Python; Databricks works out the order, runs it, retries, and checks data quality with *expectations*. | Planned extra (Medium level). Databricks-only syntax; Free Edition allows 1 active pipeline per type. |
| **Job** | [Lakeflow Jobs](https://docs.databricks.com/aws/en/jobs/): orchestrates notebooks, dbt, SQL and pipelines as tasks with dependencies, schedule, retries and alerts. | ✅ Used in every project, step 6. |

**Why we start with notebooks + dbt + a Job**
- **Fundamentals before abstraction:** writing the reads, writes, idempotency, ordering and quality checks by hand is what makes it clear what a declarative pipeline automates later.
- **Portability:** PySpark, Spark SQL and dbt work on any platform (Databricks, Snowflake, BigQuery, Fabric...). Declarative pipeline code only runs on Databricks.
- **Industry standard:** dbt is the most common tool for the transformation layer in data teams; notebooks + an orchestrated job is the most common Databricks setup.

**Planned:** a Medium-level project rebuilds one of the earlier pipelines with Lakeflow Declarative Pipelines (expectations instead of dbt tests) and compares both: lines of code, run time, data quality handling, what each one hides. Optionally, Lakeflow Connect if a supported source is available.

## Fixed stack (every project)

- Medallion architecture: bronze → silver → gold
- Spark / PySpark and Spark SQL
- Delta Lake
- Unity Catalog
- dbt (dbt-databricks): silver → gold models and their tests
- Lakeflow Jobs (Workflows) for orchestration
- Databricks CLI
- Git + GitHub (branches and pull requests) from PowerShell, and VS Code
- AI/BI Dashboard to close with analysis, when it fits

## Levels

| Level | What gets altered |
|-------|-------------------|
| Low | No step or one step, with a simple problem |
| Medium | Two or three steps, or one extra tool |
| High | Four or more steps, hard problems or several extra tools |

## How difficulty is altered

Two ways: break the data or the process of a step, or swap that step's tool for a more advanced one.

| Step | Break the step | Extra tool (optional) |
|------|----------------|-----------------------|
| 1 Ingest | Multiple sources, incremental loads, schema changes | Auto Loader, Structured Streaming, external API + Databricks Secrets, Lakeflow Connect (ingestion pipeline) |
| 2 Explore | Undocumented data | — |
| 3 Clean | Injected nulls, duplicates, mixed formats, bad dates | pytest for the cleaning functions |
| 4 Validate | Stricter rules, quarantine table | Lakeflow Declarative Pipelines (ETL pipeline with expectations), see [why later](#why-notebooks--dbt--jobs-first-and-when-lakeflow-pipelines) |
| 5 Model | SCD2, complex joins | — |
| 6 Orchestrate | Dependencies, retries, failures | Airflow in Docker instead of Lakeflow Jobs, Asset Bundles, GitHub Actions (CI) |

## Tools to master

Full list so none get lost. Each one is checked when a project really uses it.

**Fixed stack (every project)**
- [ ] Databricks Free Edition
- [ ] Spark / PySpark
- [ ] Spark SQL
- [ ] Delta Lake (MERGE, time travel)
- [ ] Unity Catalog
- [ ] Lakeflow Jobs (Workflows)
- [ ] dbt (dbt-databricks)
- [ ] Databricks CLI
- [ ] AI/BI Dashboards
- [ ] Git
- [ ] GitHub (branches, pull requests)
- [ ] PowerShell
- [ ] VS Code
- [ ] Python
- [ ] SQL

**Extras to raise difficulty**
- [ ] Auto Loader
- [ ] Structured Streaming
- [ ] Lakeflow Declarative Pipelines (ETL pipeline, expectations)
- [ ] Lakeflow Connect (ingestion pipeline)
- [ ] Databricks Asset Bundles
- [ ] Databricks Secrets + external APIs
- [ ] GitHub Actions
- [ ] pytest
- [ ] Docker (Docker Desktop)
- [ ] Apache Airflow
- [ ] Optional: Kafka, Terraform, Power BI

## Repo structure

```
databricks-data-pipelines/
├── README.md            project index (start here)
├── LICENSE
├── requirements.txt     pinned Python packages for the laptop side (dbt-databricks)
├── .gitignore           what is never committed (.venv, profiles.yml, data, .env)
├── .env.example         variable names only, with xxx values
├── .venv/               shared virtual environment, laptop only (ignored by Git)
├── docs/
│   ├── standard.md      the method: flow, rules, conventions (source of truth)
│   ├── setup.md         one-time laptop and workspace setup
│   ├── cheatsheet.md    PySpark + Spark SQL reference by step
│   └── images/          screenshots used by the docs
└── projects/
    ├── README.md        how projects are organised
    ├── p001-online-retail-sales/
    └── p002-.../
```

The same tree exists in three places, kept in sync by Git: **GitHub** (the source of truth), the **laptop** (`D:\Proyectos\databricks-data-pipelines`) and the **Databricks Git folder** (`Home/databricks-data-pipelines`). The only exceptions are files ignored by Git (`.venv/`, `dbt/profiles.yml`, `.env`), which live only on the laptop.

Projects use 3 digits: `p001`, `p002`, ... Progress is referenced as `P001.4` (project 1, step 4); step 0 is the project's setup (`P001.0`).

## Project template

```
pNNN-topic/
├── README.md              business context, steps, progress, results, learnings
├── setup.sql              Unity Catalog objects (catalog, schemas, volume), idempotent
├── notebooks/
│   ├── 01_ingestion       step 1 · PySpark: download source into the Volume + load bronze
│   ├── 02_exploration     step 2 · Spark SQL: profile the data (not a job task)
│   ├── 03_cleaning        step 3 · PySpark + Spark SQL: build silver
│   └── 99_showcase        final summary, committed with outputs
├── dbt/                   steps 4-5 · tests on silver + gold models
│   └── profiles.yml       local connection (ignored by Git)
├── jobs/
│   └── pNNN_pipeline.json step 6 · Lakeflow job exported as code
├── src/                   reusable Python functions (when needed)
├── tests/                 pytest for src/ (when needed)
├── data/
│   ├── README.md          source URL, license, Volume path, manual fallback
│   └── sample/            small sample only (never the full dataset)
└── evidence/              the few screenshots requested (usually 3)
```

Notebook numbers follow the 6-step flow (`01` = step 1 Ingest, `02` = step 2 Explore, `03` = step 3 Clean); steps 4 and 5 live in `dbt/`, step 6 in `jobs/`. `99` keeps the showcase last.

Project `README.md` sections, in this order:

1. Business context (problem, business questions → gold tables, dataset with column dictionary, scope)
2. Architecture (diagram)
3. Stack
4. How to reproduce
5. Steps
6. Progress (checklist)
7. Results (answers to the business questions)
8. Learnings
9. Issues & solutions
10. Learning questions
11. Evidence

The README links to the `99_showcase` notebook (from Results).

## Final showcase

Every project ends with the notebook `notebooks/99_showcase`: one notebook that tells the story of the pipeline from raw file to business answer. Easy to read and to present in a few minutes. Short: a project showcase, not course notes.

**How it is made**
- The guide drafts it once the project is done (saves time, keeps quality even across projects).
- I run it once in Databricks and commit it **with outputs saved**, so GitHub renders the tables and charts.
- The README links to it.

**Template (sections in this order)**

1. **Header:** title with the project number (`p001 · Online retail sales`), a row of badges (platform, stack, dataset, status) and one paragraph with the scenario: who needs what and why.
2. **Objectives:** 3 or 4 numbered lines.
3. **Pipeline at a glance:** layer diagram bronze → silver → gold (Mermaid or a small image), with table names, and a table *Step · Tool · Output*.
4. **The 6 steps:** one short block per step, always with the same rhythm:
   - one or two lines on what was done and why;
   - the key query or a short code cell (only the important lines, never the full notebook);
   - the output (table or chart);
   - a bold **Result:** with concrete numbers, or **Interpretation:** when the output needs reading (e.g. "541,909 → 397,884 rows; 135,080 rows without `CustomerID` dropped").
5. **Row counts per layer:** one query that returns bronze, silver and gold counts side by side.
6. **Data quality:** the dbt tests and checks with their result (pass/fail, failing rows).
7. **Gold results:** each gold table with a native Databricks chart and one line of reading.
8. **Business findings:** 3 to 5 bullets that answer the problem.
9. **Two-minute summary:** one paragraph in first person that explains the whole project end to end, plus a recap table *Step · Tools · Result*.
10. **Learnings:** short bullets, each starting with a bold direct statement (e.g. "**Deduplicate on the business key**, not the full row").

**Style rules**
- Each section opens with a `##` heading and one emoji at most; one idea per cell.
- Numbers always concrete and formatted (`397,884`, `£8.9M`), never "many rows".
- Every chart or screenshot has a one-line italic caption below it that says what to look at.
- Markdown explains, code proves: no long theory, no repeated code.
- Target: about 30 to 40 cells and readable in 5 minutes.

**Screenshots**
- Charts in the notebook replace most screenshots.
- The guide says exactly when and where to take each screenshot during the project, and names the file. Usually only 3:
  - `evidence/job_run.png`: a successful Lakeflow Jobs run.
  - `evidence/dashboard.png`: the AI/BI Dashboard.
  - `evidence/uc_lineage.png`: Unity Catalog lineage of a gold table.
- The showcase embeds them (`![caption](../evidence/job_run.png)`) in steps 6 and 7.

## Conventions

**Unity Catalog**
- Catalog: `pipelines`
- Schemas per project: `p001_bronze`, `p001_silver`, `p001_gold`
- Tables in snake_case and plural: `pipelines.p001_silver.sales`
- Job: `p001_pipeline`

**Git**
- `main` always stable: it is what the job runs. Nobody commits to `main` directly.
- One branch per step: `p001/03-cleaning`, merged into `main` through a pull request (squash merge), then the branch is deleted.
- In the Databricks Git folder, switch to the same step branch before editing notebooks; after the merge, switch it back to `main` and pull.
- Commits: `type(p001): message`, with `type` = `feat`, `fix`, `docs` or `chore`.
  - E.g.: `feat(p001): ingest sales into bronze`

**Code**
- Names in snake_case, in English.

## Security

- Never passwords, tokens or credentials in the repo.
- They go in **Databricks Secrets**, in the local CLI and dbt profiles, or in a `.env` (ignored by `.gitignore`).
- An API key used by a notebook lives in a secret scope (`databricks secrets create-scope`, `databricks secrets put-secret`) and is read with `dbutils.secrets.get(scope, key)`; it is never printed or passed as a plain job parameter.
- The job runs with its owner's identity and the dbt task uses the SQL warehouse: no personal tokens inside the job.
- The repo only has `.env.example`, with `xxx` values.
- Heavy raw data stays out of the repo; only small samples in `data/sample/`.

## Working session

How every session runs, step by step:

1. **Start:** `git pull` and state the current step (e.g. `P001.0`; step 0 is the project's setup).
2. **The guide explains the step:** a short concept and why it matters in real data teams, the goal, the logic in words, the functions or commands to look up, a link to the official docs, and where to click in each tool.
3. **I write the code and run the commands.** Pipeline code is always written by me.
4. **I report the result** (output, error or code):
   - It works → the step is closed.
   - It fails → we fix it on the spot.
   - I'm stuck → hints in three levels: an idea, then the exact function, then a short snippet. Full code only when I ask for it explicitly.
5. **Code review:** errors, bad practices and improvements, each with the reason.
6. **End:** commit, push and note the next step.

Git and dbt are always guided with every command explained.

## Session start and close

**Start** (PowerShell, from `D:\Proyectos\databricks-data-pipelines`)
```powershell
git checkout main
git pull
git checkout -b p001/03-cleaning     # only when a new step starts; otherwise: git checkout p001/03-cleaning
.\.venv\Scripts\Activate.ps1         # the repo's shared venv
```
In Databricks, switch the Git folder to the same branch and check which step we are on (e.g. `P001.4`).

**Close**
```powershell
git pull                             # bring the commits made from the web UI
git status                           # check what changed before adding
git add <files>
git commit -m "type(p001): message"
git push -u origin p001/03-cleaning
```
When the step is finished: open the PR, review the diff, squash merge, delete the branch, `git checkout main` + `git pull`, and note the next step.
