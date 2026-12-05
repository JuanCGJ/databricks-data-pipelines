# databricks-data-pipelines

Personal Data Engineering and Analytics Engineering practice on Databricks: end-to-end ETL/ELT pipelines (bronze → silver → gold) with PySpark, Spark SQL, Delta Lake, Unity Catalog, dbt, Lakeflow Jobs, Git/GitHub and BI.

The whole method (flow, levels, structure, conventions and tools) is in **[docs/standard.md](docs/standard.md)**. One-time laptop setup: **[docs/setup.md](docs/setup.md)**. Datasets are not committed: each project's `data/README.md` explains how to download them and where to put them.

## Projects

Every project is hybrid: Databricks web UI + terminal (PowerShell, VS Code). Same stack every time; difficulty goes up by altering steps of the flow.

| Project | Level | Topic | Altered steps | Status |
|---------|-------|-------|---------------|--------|
| [p001](projects/p001-online-retail-sales/) | Low | Online retail sales | 3 Clean (naturally dirty data) | Set up |
