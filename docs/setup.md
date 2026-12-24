# Laptop setup (one time)

Done once, before the first project (step `P001.0`). Windows + PowerShell. Every later project reuses it.

**Never use `C:`** beyond the base installs already there (Python, Git, VS Code, Databricks CLI, GitHub CLI). Everything else lives in `D:\Proyectos`: the repo, its shared virtual environment and packages, and each project's config (dbt `profiles.yml`) and documents. Before installing or downloading anything, check that it lands inside the repo folder on `D:`.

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

One `.venv` at the repo root, shared by every project (same base tools for all), built from the root `requirements.txt` with pinned versions. Only a project that needs different tools (e.g. Airflow) gets its own `.venv` inside its folder.

```powershell
cd D:\Proyectos\databricks-data-pipelines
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
pip install -r requirements.txt                   # pinned packages (dbt-databricks)
dbt --version                                     # shows dbt-core and the databricks plugin
```

When a new package is needed: `pip install <package>`, then `pip freeze > requirements.txt` (or add the line by hand with the exact version) and commit it.

- Python 3.14 shows a `pydantic` warning with dbt. If `dbt debug` fails later, recreate the venv with Python 3.13.
- The dbt `profiles.yml` lives in each project's `dbt/` folder and is ignored by Git. Create it from the template in the dbt step, then fill in `host` and `http_path` (Databricks → *SQL Warehouses* → *Serverless Starter Warehouse* → *Connection details*):
  ```powershell
  cd projects\p001-online-retail-sales\dbt
  Copy-Item profiles.yml.example profiles.yml
  dbt debug        # first time: opens the browser to log in (OAuth, no token in the file)
  ```
  The target is `dev` (the laptop). Production dbt runs in the job.
- Docs: [dbt-databricks setup](https://docs.getdbt.com/docs/core/connect-data-platform/databricks-setup)

## 5. Databricks workspace

- **Default SQL warehouse:** *SQL Warehouses* → *Serverless Starter* (the only one in Free Edition). Use it in the SQL Editor.
- **Git folder:** see section 6.

## 6. Connect the repo to Databricks (Git folder)

**What it is:** a *Git folder* is a copy of the GitHub repo inside the Databricks workspace. It has a branch selector and a Git dialog (pull, commit, push), like `git` in PowerShell but in the web UI.

**Why:** in a company, production code lives in Git, never only in someone's workspace. Notebooks are written in the Git folder, reviewed through a pull request and merged into `main`; the Lakeflow job then reads its code from `main` on GitHub. The Git folder is the **dev** copy; the job is **prod**.

**Connect it (once):**

1. **Link GitHub to Databricks:** top-right user icon → *Settings* → *Linked accounts* → *Git integration* → provider **GitHub** → *Link Git account* → authorize the **Databricks GitHub App** in the browser and give it access to `databricks-data-pipelines`. No personal access token is copied anywhere.
2. **Create the Git folder:** left sidebar *Workspace* → *Home* → *Create* → *Git folder*.
   - Git repository URL: `https://github.com/JuanCGJ/databricks-data-pipelines.git`
   - Git provider: **GitHub** (filled in from the URL)
   - Folder name: `databricks-data-pipelines`
   - *Create Git folder*.
3. **Check:** `Home/databricks-data-pipelines` shows the repo files and the branch selector shows `main`.

**Daily use:**

| When | In the Git folder |
|------|-------------------|
| A step starts | Branch selector → switch to the step branch (e.g. `p001/01-ingestion`, created from PowerShell and pushed) or create it there from `main`. Never edit notebooks on `main`. |
| Work is ready | Branch name → Git dialog → review the changed files → commit message `type(p001): message` → *Commit & Push*. Then `git pull` on the laptop. |
| A PR was merged | Switch back to `main` → *Pull*. |

Docs: [Connect your Git provider](https://docs.databricks.com/aws/en/repos/get-access-tokens-from-git-provider) · [Git folders](https://docs.databricks.com/aws/en/repos/)

## What is never committed

`.venv/`, `profiles.yml`, dbt `target/` and `logs/`, `.env`, `.databrickscfg`, and data files (`*.zip`, `*.xlsx`, `data/raw/`). All of them are in `.gitignore`.

## Data

Nothing to download on the laptop: each project's `01_ingestion` notebook downloads its data from the source straight into a Databricks Volume. Only if a source is blocked, the project's `data/README.md` gives the manual `databricks fs cp` fallback.
