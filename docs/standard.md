# Repo standard

Single document with the working method. It is adjusted as we go.

**Core idea:** every project is the same and **hybrid** from p001: I work with the Databricks web UI and the terminal open at the same time, like a real data team. Same stack every time; difficulty goes up by altering or "breaking" steps.

**Fixed rules**
- Every project uses **PySpark and Spark SQL**, never only one of them.
- **Git and dbt** are guided step by step, explaining each command, because they are the newest skills.
- Everything in the repo is written in English.

## How it works

1. I say **"new project"**.
2. I get a **project card**:
   - **Problem:** the business question to answer.
   - **Data:** external source or data I create.
   - **Level:** Low, Medium or High.
   - **Altered steps:** which steps get broken and how (see [table](#how-difficulty-is-altered)).
   - **Result:** which gold tables and which dashboard exist at the end.
3. I approve the card.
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
- Local dbt Core (`dbt-databricks`): `dbt run` and `dbt test` against Databricks (silver → gold). The job also runs dbt with a dbt task (if Free Edition does not allow it, dbt runs from the terminal).

**One-time setup (in p001):** install the Databricks CLI, `dbt-databricks` and GitHub CLI (`gh`); authenticate with `databricks auth login` and `gh auth login`. Credentials stay in local profiles (`~/.databrickscfg`, and the dbt `profiles.yml` inside the project, ignored by Git), never committed. See [Laptop setup](#laptop-setup).

## Laptop setup

Full commands, in order: **[docs/setup.md](setup.md)**. Summary:

Keep `C:` free: everything that grows lives inside the repo folder on `D:\Proyectos\databricks-data-pipelines`. Only general installs (Python, Git, Databricks CLI, GitHub CLI) go on `C:`.

- **Virtual environment** in the repo root: `python -m venv .venv`, then `.\.venv\Scripts\Activate.ps1`.
- **No pip cache:** with the venv active, `pip config --site set global.no-cache-dir true` (the setting is saved inside `.venv`, so it only affects this project).
- **dbt profile** inside the project: `profiles.yml` sits in the project's `dbt/` folder (dbt reads it from the folder where it runs), not in `~/.dbt/`.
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
- **Fallback** only when Free Edition cannot reach the source domain (outbound internet is limited): download on the laptop and upload with `databricks fs cp <file> dbfs:/Volumes/pipelines/pNNN_bronze/raw_files/`, then delete the local copy.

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
| 1 Ingest | Multiple sources, incremental loads, schema changes | Auto Loader, Structured Streaming, external API + Databricks Secrets |
| 2 Explore | Undocumented data | — |
| 3 Clean | Injected nulls, duplicates, mixed formats, bad dates | pytest for the cleaning functions |
| 4 Validate | Stricter rules, quarantine table | Lakeflow Declarative Pipelines (expectations) |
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
- [ ] Lakeflow Declarative Pipelines (expectations)
- [ ] Databricks Asset Bundles
- [ ] Databricks Secrets + external APIs
- [ ] GitHub Actions
- [ ] pytest
- [ ] Docker (Docker Desktop)
- [ ] Apache Airflow
- [ ] Optional: Kafka, Terraform, Power BI

## Repo structure

```
README.md          project index
docs/standard.md   this document
docs/setup.md      one-time laptop setup
projects/
  p001-retail-sales/
  p002-.../
.gitignore
.env.example
LICENSE
```

Projects use 3 digits: `p001`, `p002`, ... Progress is referenced as `P001.4` (project 1, step 4); step 0 is the project's setup (`P001.0`).

## Project template

```
pNNN-topic/
  README.md
  setup.sql     Unity Catalog objects (catalog, schemas, volume), idempotent
  notebooks/
    01_ingestion     PySpark
    02_exploration   Spark SQL
    03_cleaning      PySpark + Spark SQL
    99_showcase      final summary, committed with outputs
  dbt/          validation (tests) and gold modeling (models)
  src/          reusable functions
  tests/        tests
  data/
    README.md   source URL, license, Volume path, manual fallback
    sample/     small samples (never heavy data)
  jobs/         job definition
  evidence/     the few screenshots requested (usually 3)
```

Project `README.md` sections, in this order:

1. Objective
2. Architecture (diagram)
3. Stack
4. Data (source and license)
5. How to reproduce
6. Steps
7. Progress (checklist)
8. Results
9. Learnings
10. Issues & solutions
11. Learning questions
12. Evidence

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
- `main` always stable.
- One branch per step: `p001/03-cleaning`, merged into `main` through a pull request.
- Commits: `type(p001): message`, with `type` = `feat`, `fix`, `docs` or `chore`.
  - E.g.: `feat(p001): ingest sales into bronze`

**Code**
- Names in snake_case, in English.

## Security

- Never passwords, tokens or credentials in the repo.
- They go in **Databricks Secrets**, in the local CLI and dbt profiles, or in a `.env` (ignored by `.gitignore`).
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

**Start** (PowerShell)
```powershell
git checkout main
git pull
git checkout -b p001/03-cleaning
```
Open the Databricks web UI and check which step we are on (e.g. `P001.4`).

**Close**
```powershell
git pull
git add .
git commit -m "type(p001): message"
git push
```
Open the PR, merge it and note the next step.
