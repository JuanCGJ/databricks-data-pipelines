# Estándar del repo

Documento único con el método de trabajo. Se ajusta a medida que avanzamos.

## Cómo funciona

1. Digo **"nuevo proyecto"**.
2. Recibo una **ficha de 5 líneas**:
   - **Problema:** la pregunta de negocio a resolver.
   - **Datos:** fuente externa o datos creados por mí.
   - **Nivel:** Bajo, Medio o Alto, según la posición del proyecto en su [ciclo de 9](#ciclos-y-niveles). De unas horas a un día.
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

## Ciclos y niveles

Los proyectos van en **ciclos de 9**: 3 Bajo, 3 Medio, 3 Alto, y vuelve a empezar.

| Posición en el ciclo | Ejemplos | Nivel |
|----------------------|----------|-------|
| 1–3 | p001–p003, p010–p012, ... | Bajo |
| 4–6 | p004–p006, p013–p015, ... | Medio |
| 7–9 | p007–p009, p016–p018, ... | Alto |

**Regla:** cada ciclo trae herramientas que aún no he usado (guía: la lista de [herramientas a dominar](#herramientas-a-dominar)). Siempre con los mismos 6 pasos.

| Nivel | Qué tipo de datos | Herramientas que se practican |
|-------|-------------------|-------------------------------|
| Bajo | Dataset público y limpio, por lotes o incremental | Databricks Free Edition, notebooks (PySpark y Spark SQL), Delta Lake (MERGE, time travel), Unity Catalog, Workflows, Git con ramas y PRs, PowerShell, AI/BI Dashboards |
| Medio | Varias fuentes reales con errores, incluidas APIs | Auto Loader, dbt, tests de calidad, Lakeflow Declarative Pipelines, pytest, APIs externas + Secrets, Databricks CLI |
| Alto | Dataset creado con Python, con problemas a propósito (datos tardíos, cambios de esquema, volumen) | Asset Bundles, GitHub Actions (CI), Docker + Airflow, Structured Streaming; opcionales: Kafka, Terraform, Power BI |

## Stack por pieza

| Pieza | Empieza con | Evoluciona a |
|-------|-------------|--------------|
| Transformar | Notebooks PySpark / SQL | dbt |
| Orquestar | Databricks Workflows | Airflow (con Docker en local) |
| Versionar | Git + GitHub | Pull requests + GitHub Actions |
| Analizar | SQL | AI/BI Dashboards |

## Herramientas a dominar

Lista completa para no perderla de vista. Entre paréntesis, el nivel donde se practica. Se marca cuando un proyecto la usa de verdad.

**Databricks**
- [ ] Databricks Free Edition (Bajo)
- [ ] Spark / PySpark (Bajo)
- [ ] Spark SQL (Bajo)
- [ ] Delta Lake (MERGE, time travel) (Bajo)
- [ ] Unity Catalog (Bajo)
- [ ] Workflows / Jobs (Bajo)
- [ ] Auto Loader (Medio)
- [ ] Structured Streaming (Alto)
- [ ] Lakeflow Declarative Pipelines (expectations) (Medio)
- [ ] Databricks Asset Bundles (Alto)
- [ ] Databricks Secrets (Medio)
- [ ] Databricks CLI (Medio)
- [ ] AI/BI Dashboards (Bajo)

**Código y versionado**
- [ ] Git (Bajo)
- [ ] GitHub (ramas, pull requests) (Bajo)
- [ ] GitHub Actions (Alto)
- [ ] PowerShell (Bajo)
- [ ] Python (Bajo)
- [ ] SQL (Bajo)
- [ ] pytest (Medio)

**Transformación y orquestación**
- [ ] dbt (dbt-databricks) (Medio)
- [ ] Docker (Alto)
- [ ] Apache Airflow (Alto)
- [ ] APIs externas (Medio)

**Opcionales**
- [ ] Kafka (Alto)
- [ ] Terraform (Alto)
- [ ] Power BI (Alto)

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
