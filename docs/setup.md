# Laptop setup (one time)

Done once, before the first project (step `P001.0`). Windows + PowerShell. Every later project reuses it.

**Never use `C:`** beyond the base installs already there (Python, Git, VS Code, Databricks CLI, GitHub CLI). Everything else lives in `D:\Proyectos`: the repo, one virtual environment per project, its packages, its config (dbt `profiles.yml`) and its documents. Before installing or downloading anything, check that it lands inside the project folder on `D:`.

**Prerequisites:** Python (3.10–3.13 recommended), Git, VS Code, a [Databricks Free Edition](https://www.databricks.com/learn/free-edition) account and a GitHub account.

## 1. Clone the repo

```powershell
cd D:\Proyectos
git clone https://github.com/JuanCGJ/databricks-data-pipelines.git
cd databricks-data-pipelines
```

## 2. Databricks CLI

```powershell
winget install Databricks.DatabricksCLI
databricks -v                       # check the version
databricks auth login --host <workspace-url> --profile DEFAULT
databricks auth profiles            # the DEFAULT profile shows Valid: YES
databricks current-user me          # returns your user: auth works
```

- `<workspace-url>` is the address of your workspace in the browser (e.g. `https://dbc-xxxx.cloud.databricks.com`).
- `auth login` opens the browser (OAuth). The profile is saved in `~/.databrickscfg`, outside the repo. No token is ever copied into the repo.
- Docs: [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install)

## 3. GitHub CLI

```powershell
winget install GitHub.cli
gh auth login        # GitHub.com → HTTPS → Login with a web browser
gh auth status       # shows the logged-in account
```

Docs: [gh auth login](https://cli.github.com/manual/gh_auth_login)

## 4. Project virtual environment + dbt (once per project)

Each project has its own `.venv` inside its folder and a `requirements.txt` with pinned versions. From the project folder (e.g. p001):

```powershell
cd D:\Proyectos\databricks-data-pipelines\projects\p001-online-retail-sales
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the script, allow local scripts once for your user and activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

With the venv active (prompt starts with `(.venv)`):

```powershell
pip config --site set global.no-cache-dir true   # no pip cache on C:, saved inside this .venv
pip install -r requirements.txt                   # the project's pinned packages (dbt-databricks)
dbt --version                                     # shows dbt-core and the databricks plugin
```

The first time a project needs a new package: `pip install <package>`, then `pip freeze > requirements.txt` (or add the line by hand with the exact version) and commit it.

- Python 3.14 shows a `pydantic` warning with dbt. If `dbt debug` fails later, recreate the venv with Python 3.13.
- The dbt `profiles.yml` lives in each project's `dbt/` folder and is ignored by Git. It is created in the dbt step of each project, with a `dev` target (the laptop). Production dbt runs in the job.
- Moving from an old repo-root `.venv`: create the project one as above, then delete the root `.venv` folder.
- Docs: [dbt-databricks setup](https://docs.getdbt.com/docs/core/connect-data-platform/databricks-setup)

## 5. Databricks workspace

- **Default SQL warehouse:** *SQL Warehouses* → *Serverless Starter* (the only one in Free Edition). Use it in the SQL Editor.
- **Git folder:** *Workspace* → *Create* → *Git folder* → paste the repo URL. Notebooks are edited there, on the current step branch, and committed from the web UI. This is the **dev** copy; the job runs `main` straight from GitHub.

## What is never committed

`.venv/`, `profiles.yml`, dbt `target/` and `logs/`, `.env`, `.databrickscfg`, and data files (`*.zip`, `*.xlsx`, `data/raw/`). All of them are in `.gitignore`.

## Data

Nothing to download on the laptop: each project's `01_ingestion` notebook downloads its data from the source straight into a Databricks Volume. Only if a source is blocked, the project's `data/README.md` gives the manual `databricks fs cp` fallback.
