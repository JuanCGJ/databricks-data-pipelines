# databricks-data-pipelines

Personal Data Engineering and Analytics Engineering practice on Databricks: end-to-end ETL/ELT pipelines (bronze → silver → gold) with PySpark, Spark SQL, Delta Lake, Unity Catalog, dbt, Lakeflow Jobs, Git/GitHub and BI.

The whole method (flow, levels, structure, conventions and tools) is in **[docs/standard.md](docs/standard.md)**. One-time laptop setup: **[docs/setup.md](docs/setup.md)**. Datasets are not committed: each project's ingestion notebook downloads its data from the original source straight into Databricks (see the project's `data/README.md`).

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

Each project follows the same template: see [Project template](docs/standard.md#project-template).

## Projects

Every project is hybrid: Databricks web UI + terminal (PowerShell, VS Code). Same stack every time; difficulty goes up by altering steps of the flow.

| Project | Level | Topic | Altered steps | Status |
|---------|-------|-------|---------------|--------|
| [p001](projects/p001-online-retail-sales/) | Low | Online retail sales | 3 Clean (naturally dirty data) | Set up |
