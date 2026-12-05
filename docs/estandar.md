# Estándar del repo

Documento único con el método de trabajo. Se ajusta a medida que avanzamos.

**Idea central:** todos los proyectos usan el mismo stack completo desde p001. Lo que cambia es la dificultad, y se sube alterando o "dañando" uno o más de los 6 pasos.

## Tipos de proyecto

Ambos usan la misma numeración `pNNN`, los mismos 6 pasos y la arquitectura medallion.

| Tipo | Cuándo | Dónde se trabaja | Qué suma |
|------|--------|------------------|----------|
| **Estándar** | Por defecto ("nuevo proyecto") | Databricks + mi laptop (VS Code, Git, PowerShell) | El [stack fijo](#stack-fijo-todos-los-proyectos); la dificultad sube alterando pasos |
| **Producción** | Cuando digo "hoy hacemos proyecto producción" | Proyecto real completo desde la laptop | El stack fijo + herramientas locales (ver [abajo](#proyecto-producción)) |

## Flujo de trabajo por tipo

En los dos tipos los datos se procesan en Databricks; lo que cambia es desde dónde lo controlo.

**Estándar (web de Databricks)**
1. PowerShell: `git pull` y crear la rama del paso (único uso de terminal, para practicar Git).
2. Databricks web, en la Git folder del repo: notebooks de ingesta, exploración y limpieza (bronze → silver).
3. dbt: el proyecto vive en la carpeta `dbt/` del repo. Los archivos se editan en el editor web de Databricks y dbt se ejecuta con un job de Workflows que tiene una **tarea dbt** (silver → gold + tests). No hace falta instalar dbt en la laptop.
4. Un job de Workflows orquesta todo.
5. AI/BI Dashboard con las tablas gold.
6. Commit, push, PR y merge.

**Producción (laptop y terminal)**
- VS Code + PowerShell.
- dbt Core instalado en local (`pip install dbt-databricks`); `dbt run` y `dbt test` contra Databricks.
- Databricks CLI + Asset Bundles para desplegar.
- Docker + Airflow para orquestar Databricks.
- pytest + GitHub Actions.
- Databricks sigue siendo el motor de cómputo.

## Cómo funciona

1. Digo **"nuevo proyecto"** (estándar) o **"hoy hacemos proyecto producción"**.
2. Recibo una **ficha**:
   - **Tipo:** Estándar o Producción.
   - **Problema:** la pregunta de negocio a resolver.
   - **Datos:** fuente externa o datos creados por mí.
   - **Nivel:** Bajo, Medio o Alto.
   - **Pasos alterados:** qué pasos se dañan y cómo (ver [tabla](#cómo-se-altera-la-dificultad)).
   - **Resultado:** qué tablas gold y qué dashboard quedan al final.
3. Apruebo la ficha.
4. Hago los 6 pasos del flujo base.
5. Cierro el proyecto (README completo, evidencia, PR a `main`).

## Flujo base (6 pasos)

| # | Paso | Capa | Herramienta principal |
|---|------|------|-----------------------|
| 1 | Ingerir | bronze | PySpark |
| 2 | Explorar | — | Spark SQL |
| 3 | Limpiar | silver | PySpark / dbt |
| 4 | Validar (reglas de calidad) | silver | tests de dbt |
| 5 | Modelar | gold | dbt |
| 6 | Orquestar y documentar | — | Workflows, AI/BI Dashboard |

## Stack fijo (todos los proyectos)

- Arquitectura medallion: bronze → silver → gold
- Spark / PySpark y Spark SQL
- Delta Lake
- Unity Catalog
- dbt (dbt-databricks): modelos silver → gold y sus tests
- Databricks Workflows para orquestar
- Git + GitHub (ramas y pull requests), desde PowerShell
- AI/BI Dashboard para cerrar con análisis, cuando aplique

## Niveles

| Nivel | Pasos alterados |
|-------|-----------------|
| Bajo | Ninguno o uno, con un problema simple |
| Medio | Dos o tres pasos |
| Alto | Cuatro o más, o problemas difíciles (cambios de esquema, SCD2, fallos en la orquestación) |

## Cómo se altera la dificultad

| Paso | Formas de alterarlo |
|------|---------------------|
| 1 Ingerir | Varias fuentes, API, cargas incrementales, cambios de esquema |
| 2 Explorar | Datos sin documentación |
| 3 Limpiar | Nulos, duplicados, formatos mezclados, fechas erróneas (inyectados) |
| 4 Validar | Reglas de calidad más estrictas, tabla de cuarentena |
| 5 Modelar | SCD2, joins complejos |
| 6 Orquestar | Dependencias, reintentos, fallos |

## Proyecto producción

Proyecto completo como en un entorno real, montado desde la laptop. Requiere **Docker Desktop** instalado.

- Docker + Apache Airflow orquestando los jobs de Databricks
- Databricks CLI y Asset Bundles para desplegar
- GitHub Actions (CI) y pytest
- APIs externas con Databricks Secrets

La dificultad también se ajusta alterando pasos, igual que en el estándar.

## Herramientas a dominar

Lista completa para no perderla de vista. Se marca cuando un proyecto la usa de verdad.

**Stack fijo (todos los proyectos)**
- [ ] Databricks Free Edition
- [ ] Spark / PySpark
- [ ] Spark SQL
- [ ] Delta Lake (MERGE, time travel)
- [ ] Unity Catalog
- [ ] Workflows / Jobs
- [ ] dbt (dbt-databricks)
- [ ] AI/BI Dashboards
- [ ] Git
- [ ] GitHub (ramas, pull requests)
- [ ] PowerShell
- [ ] Python
- [ ] SQL

**Para incorporar en la práctica**
- [ ] Auto Loader
- [ ] Structured Streaming
- [ ] Lakeflow Declarative Pipelines (expectations)
- [ ] Databricks Asset Bundles
- [ ] Databricks Secrets + APIs externas
- [ ] Databricks CLI
- [ ] GitHub Actions
- [ ] pytest
- [ ] Opcionales: Kafka, Terraform, Power BI

**Proyecto producción**
- [ ] Docker (Docker Desktop)
- [ ] Apache Airflow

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
  dbt/          proyecto dbt (modelos y tests)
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
