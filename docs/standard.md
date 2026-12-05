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
5. I close the project (full README, evidence, PR to `main`).

## Base flow (6 steps)

| # | Step | Layer | Where | Language |
|---|------|-------|-------|----------|
| 1 | Ingest | bronze | 🌐 notebook | PySpark |
| 2 | Explore | — | 🌐 notebook | Spark SQL |
| 3 | Clean | silver | 🌐 notebook | PySpark + Spark SQL |
| 4 | Validate (quality rules) | silver | 💻 dbt tests | SQL |
| 5 | Model | gold | 💻 dbt models | SQL |
| 6 | Orchestrate and document | — | 🌐 Lakeflow Jobs + AI/BI Dashboard, 💻 README and PR | — |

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

**One-time setup (in p001):** install the Databricks CLI, `dbt-databricks` and GitHub CLI (`gh`); authenticate with `databricks auth login` and `gh auth login`. Credentials stay in local profiles (`~/.databrickscfg`, `~/.dbt/profiles.yml`), outside the repo.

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
  notebooks/
    01_ingestion     PySpark
    02_exploration   Spark SQL
    03_cleaning      PySpark + Spark SQL
  dbt/          validation (tests) and gold modeling (models)
  src/          reusable functions
  tests/        tests
  data/sample/  small samples (never heavy data)
  jobs/         job definition
  evidence/     screenshots
```

Project `README.md` sections, in this order:

1. Objective
2. Architecture (diagram)
3. Stack
4. Data (source and license)
5. Steps
6. Progress (checklist)
7. Results
8. Learnings
9. Issues & solutions
10. Learning questions
11. Evidence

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
