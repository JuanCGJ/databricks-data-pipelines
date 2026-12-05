# Laptop setup (one time)

Done once, before the first project (step `P001.0`). Windows + PowerShell. Every later project reuses it.

**Keep `C:` free:** only general installs (Python, Git, Databricks CLI, GitHub CLI) go on `C:`. Everything that grows (virtual environment, dbt config, data) lives inside the repo folder, e.g. `D:\Proyectos\databricks-data-pipelines`.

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

## 4. Python virtual environment + dbt

From the repo root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the script, allow local scripts once for your user and activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

With the venv active (prompt starts with `(.venv)`):

```powershell
pip config --site set global.no-cache-dir true   # no pip cache on C:, saved inside .venv
pip install dbt-databricks
dbt --version                                     # shows dbt-core and the databricks plugin
```

- Python 3.14 shows a `pydantic` warning with dbt. If `dbt debug` fails later, recreate the venv with Python 3.13.
- The dbt `profiles.yml` lives in each project's `dbt/` folder and is ignored by Git. It is created in the dbt step of each project.
- Docs: [dbt-databricks setup](https://docs.getdbt.com/docs/core/connect-data-platform/databricks-setup)

## 5. Databricks workspace

- **Default SQL warehouse:** *SQL Warehouses* → *Serverless Starter* (the only one in Free Edition). Use it in the SQL Editor.
- **Git folder:** *Workspace* → *Create* → *Git folder* → paste the repo URL. Notebooks are edited there and committed from the web UI.

## What is never committed

`.venv/`, `profiles.yml`, dbt `target/` and `logs/`, `.env`, `.databrickscfg` and every `data/raw/` folder. All of them are in `.gitignore`.

## Data

Nothing to download on the laptop: each project's `01_ingestion` notebook downloads its data from the source straight into a Databricks Volume. Only if a source is blocked, the project's `data/README.md` gives the manual `databricks fs cp` fallback.
