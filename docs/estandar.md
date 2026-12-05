# Estándar del repo

Documento único con el método de trabajo. Se ajusta a medida que avanzamos.

## Cómo funciona

1. Digo **"nuevo proyecto"**.
2. Recibo una **ficha de 5 líneas**:
   - **Problema:** la pregunta de negocio a resolver.
   - **Datos:** fuente externa o datos creados por mí.
   - **Nivel:** el de su etapa en la [ruta de dominio](#ruta-de-dominio) (de unas horas a un día).
   - **Reto:** el problema que traen los datos o que se inyecta a propósito.
   - **Herramienta nueva:** una sola por proyecto.
3. Apruebo la ficha.
4. Hago los 6 pasos del flujo base.
5. Cierro el proyecto (README completo, evidencia, PR a `main`).

## Flujo base (6 pasos)

| # | Paso | Capa |
|---|------|------|
| 1 | Ingerir | bronze |
| 2 | Explorar | — |
| 3 | Limpiar | silver |
| 4 | Validar (reglas de calidad) | silver |
| 5 | Modelar | gold |
| 6 | Orquestar y documentar | — |

## Ruta de dominio

Guía (no plan fijo) de qué nivel tiene cada proyecto y qué domino en cada etapa. Siempre con los mismos 6 pasos; la meta es llegar a unos 100 proyectos.

| Etapa | Proyectos | Nivel | Lo nuevo que domino |
|-------|-----------|-------|---------------------|
| 1 | p001–p005 | Bajo | Databricks Free Edition, notebooks (PySpark y Spark SQL), Delta Lake, Unity Catalog, Workflows, Git con ramas y PRs, PowerShell |
| 2 | p006–p010 | Bajo–Medio | Cargas incrementales, MERGE y time travel, Auto Loader, AI/BI Dashboards |
| 3 | p011–p020 | Medio | dbt, tests de calidad, Lakeflow Declarative Pipelines |
| 4 | p021–p030 | Medio–Alto | Asset Bundles, GitHub Actions (CI), pytest, APIs externas + Secrets, Databricks CLI |
| 5 | p031–p100 | Alto | Docker + Airflow, Structured Streaming, datasets creados con problemas difíciles; opcionales: Kafka, Terraform, Power BI |

## Niveles

| Nivel | Datos |
|-------|-------|
| Bajo | Dataset público y limpio |
| Bajo–Medio | Dataset público con cargas por lotes o incrementales |
| Medio | Varias fuentes reales con errores |
| Medio–Alto | Fuentes reales vía API, con más automatización |
| Alto | Dataset creado con Python, con problemas a propósito (datos tardíos, cambios de esquema, volumen) |

## Stack por pieza

| Pieza | Empieza con | Evoluciona a |
|-------|-------------|--------------|
| Transformar | Notebooks PySpark / SQL | dbt |
| Orquestar | Databricks Workflows | Airflow (con Docker en local) |
| Versionar | Git + GitHub | Pull requests + GitHub Actions |
| Analizar | SQL | AI/BI Dashboards |

## Herramientas a dominar

Lista completa para no perderla de vista. Entre paréntesis, la etapa donde aparece. Se marca cuando un proyecto la usa de verdad.

**Databricks**
- [ ] Databricks Free Edition (1)
- [ ] Spark / PySpark (1)
- [ ] Spark SQL (1)
- [ ] Delta Lake (MERGE, time travel) (1–2)
- [ ] Unity Catalog (1)
- [ ] Workflows / Jobs (1)
- [ ] Auto Loader (2)
- [ ] Structured Streaming (5)
- [ ] Lakeflow Declarative Pipelines (expectations) (3)
- [ ] Databricks Asset Bundles (4)
- [ ] Databricks Secrets (4)
- [ ] Databricks CLI (4)
- [ ] AI/BI Dashboards (2)

**Código y versionado**
- [ ] Git (1)
- [ ] GitHub (ramas, pull requests) (1)
- [ ] GitHub Actions (4)
- [ ] PowerShell (1)
- [ ] Python (1)
- [ ] SQL (1)
- [ ] pytest (4)

**Transformación y orquestación**
- [ ] dbt (dbt-databricks) (3)
- [ ] Docker (5)
- [ ] Apache Airflow (5)
- [ ] APIs externas (4)

**Opcionales**
- [ ] Kafka (5)
- [ ] Terraform (5)
- [ ] Power BI (5)

## Estructura del repo

```
README.md          índice de proyectos
docs/estandar.md   este documento
projects/
  p001-ventas-retail/
  p002-.../
.gitignore
.env.example
LICENSE
```

Proyectos con 3 dígitos: `p001`, `p002`, ... El progreso se cita como `P001.4` (proyecto 1, paso 4).

## Plantilla de proyecto

```
pNNN-tema/
  README.md
  notebooks/
    01_ingesta
    02_exploracion
    03_limpieza
    04_validacion
    05_modelado
  src/          funciones reutilizables
  tests/        pruebas
  data/sample/  muestras pequeñas (nunca datos pesados)
  jobs/         definición del job
  evidence/     capturas
```

Secciones del `README.md` del proyecto, en este orden:

1. Objetivo
2. Arquitectura (diagrama)
3. Stack
4. Datos (fuente y licencia)
5. Pasos
6. Progreso (checklist)
7. Resultados
8. Aprendizajes
9. Problemas encontrados y solución
10. Preguntas de aprendizaje
11. Evidencia

## Convenciones

**Unity Catalog**
- Catálogo: `pipelines`
- Esquemas por proyecto: `p001_bronze`, `p001_silver`, `p001_gold`
- Tablas en snake_case y plural: `pipelines.p001_silver.ventas`
- Job: `p001_pipeline`

**Git**
- `main` siempre estable.
- Una rama por paso: `p001/03-limpieza`, que entra a `main` por pull request.
- Commits: `tipo(p001): mensaje`, con `tipo` = `feat`, `fix`, `docs` o `chore`.
  - Ej.: `feat(p001): ingesta de ventas a bronze`

**Código**
- Nombres en snake_case.

## Seguridad

- Nunca contraseñas, tokens ni credenciales en el repo.
- Van en **Databricks Secrets** o en un `.env` (ignorado por `.gitignore`).
- En el repo solo `.env.example`, con valores `xxx`.
- Datos crudos pesados fuera del repo; solo muestras pequeñas en `data/sample/`.

## Inicio y cierre de sesión

**Al iniciar** (PowerShell)
```powershell
git checkout main
git pull
```
Revisar en qué paso vamos (ej. `P001.4`).

**Al cerrar**
```powershell
git add .
git commit -m "tipo(p001): mensaje"
git push
```
Anotar el siguiente paso.
