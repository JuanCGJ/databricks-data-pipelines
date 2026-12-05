# Estándar del repo

Documento único con el método de trabajo. Se ajusta a medida que avanzamos.

**Idea central:** todos los proyectos son iguales y **híbridos** desde p001: trabajo con la web de Databricks y la terminal abiertas a la vez, como en un equipo de datos real. Mismo stack siempre; la dificultad sube alterando o "dañando" pasos.

**Reglas fijas**
- Cada proyecto usa **PySpark y Spark SQL**, nunca solo uno de los dos.
- **Git y dbt** se guían paso a paso, con explicación de cada comando, porque son las habilidades más nuevas.

## Cómo funciona

1. Digo **"nuevo proyecto"**.
2. Recibo una **ficha**:
   - **Problema:** la pregunta de negocio a resolver.
   - **Datos:** fuente externa o datos creados por mí.
   - **Nivel:** Bajo, Medio o Alto.
   - **Pasos alterados:** qué pasos se dañan y cómo (ver [tabla](#cómo-se-altera-la-dificultad)).
   - **Resultado:** qué tablas gold y qué dashboard quedan al final.
3. Apruebo la ficha.
4. Hago los 6 pasos del flujo base.
5. Cierro el proyecto (README completo, evidencia, PR a `main`).

## Flujo base (6 pasos)

| # | Paso | Capa | Dónde | Lenguaje |
|---|------|------|-------|----------|
| 1 | Ingerir | bronze | 🌐 notebook | PySpark |
| 2 | Explorar | — | 🌐 notebook | Spark SQL |
| 3 | Limpiar | silver | 🌐 notebook | PySpark + Spark SQL |
| 4 | Validar (reglas de calidad) | silver | 💻 tests de dbt | SQL |
| 5 | Modelar | gold | 💻 modelos dbt | SQL |
| 6 | Orquestar y documentar | — | 🌐 Lakeflow Jobs + AI/BI Dashboard, 💻 README y PR | — |

## Dos lados, siempre abiertos

Los datos se procesan siempre en Databricks; cambia desde dónde lo controlo.

**🌐 Databricks web**
- Explorar datos y escribir/depurar notebooks (bronze → silver), dentro de la Git folder del repo.
- Revisar tablas en Unity Catalog.
- Crear el job (Lakeflow Jobs, antes Workflows) y revisar sus ejecuciones.
- Construir el AI/BI Dashboard.

**💻 Terminal (PowerShell) + VS Code**
- Ciclo Git completo:
  1. `git pull` y crear la rama del paso (`p001/03-limpieza`).
  2. Tras hacer commit desde la web: `git pull`, `git log`, `git diff`.
  3. README y evidencia en VS Code; `git add`, `git commit`, `git push`.
  4. PR (`gh pr create` o en la web de GitHub) y merge.
  5. `git checkout main`, `git pull` y borrar la rama.
- Databricks CLI.
- dbt Core en local (`dbt-databricks`): `dbt run` y `dbt test` contra Databricks (silver → gold). El job también ejecuta dbt con una tarea dbt (si Free Edition no la permite, dbt se ejecuta desde la terminal).

**Preparación única (en p001):** instalar la Databricks CLI, `dbt-databricks` y GitHub CLI (`gh`); autenticarse con `databricks auth login` y `gh auth login`. Las credenciales quedan en el perfil local (`~/.databrickscfg`, `~/.dbt/profiles.yml`), fuera del repo.

## Límites de Free Edition

- Solo cómputo serverless y un SQL warehouse `2X-Small`.
- Máximo 5 tareas de jobs en paralelo; un pipeline activo por tipo.
- Salida a internet limitada a dominios de confianza: algunas APIs externas pueden no responder desde Databricks.

## Stack fijo (todos los proyectos)

- Arquitectura medallion: bronze → silver → gold
- Spark / PySpark y Spark SQL
- Delta Lake
- Unity Catalog
- dbt (dbt-databricks): modelos silver → gold y sus tests
- Lakeflow Jobs (Workflows) para orquestar
- Databricks CLI
- Git + GitHub (ramas y pull requests) desde PowerShell, y VS Code
- AI/BI Dashboard para cerrar con análisis, cuando aplique

## Niveles

| Nivel | Qué se altera |
|-------|---------------|
| Bajo | Ninguno o un paso, con un problema simple |
| Medio | Dos o tres pasos, o una herramienta extra |
| Alto | Cuatro o más pasos, problemas difíciles o varias herramientas extra |

## Cómo se altera la dificultad

Dos formas: dañar los datos o el proceso de un paso, o cambiar la herramienta de ese paso por una más avanzada.

| Paso | Dañar el paso | Herramienta extra (opcional) |
|------|---------------|------------------------------|
| 1 Ingerir | Varias fuentes, cargas incrementales, cambios de esquema | Auto Loader, Structured Streaming, API externa + Databricks Secrets |
| 2 Explorar | Datos sin documentación | — |
| 3 Limpiar | Nulos, duplicados, formatos mezclados, fechas erróneas (inyectados) | pytest para las funciones de limpieza |
| 4 Validar | Reglas más estrictas, tabla de cuarentena | Lakeflow Declarative Pipelines (expectations) |
| 5 Modelar | SCD2, joins complejos | — |
| 6 Orquestar | Dependencias, reintentos, fallos | Airflow en Docker en vez de Workflows, Asset Bundles, GitHub Actions (CI) |

## Herramientas a dominar

Lista completa para no perderla de vista. Se marca cuando un proyecto la usa de verdad.

**Stack fijo (todos los proyectos)**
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
- [ ] GitHub (ramas, pull requests)
- [ ] PowerShell
- [ ] VS Code
- [ ] Python
- [ ] SQL

**Extras para subir la dificultad**
- [ ] Auto Loader
- [ ] Structured Streaming
- [ ] Lakeflow Declarative Pipelines (expectations)
- [ ] Databricks Asset Bundles
- [ ] Databricks Secrets + APIs externas
- [ ] GitHub Actions
- [ ] pytest
- [ ] Docker (Docker Desktop)
- [ ] Apache Airflow
- [ ] Opcionales: Kafka, Terraform, Power BI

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
    01_ingesta       PySpark
    02_exploracion   Spark SQL
    03_limpieza      PySpark + Spark SQL
  dbt/          validación (tests) y modelado gold (modelos)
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
- Van en **Databricks Secrets**, en el perfil local de la CLI y de dbt, o en un `.env` (ignorado por `.gitignore`).
- En el repo solo `.env.example`, con valores `xxx`.
- Datos crudos pesados fuera del repo; solo muestras pequeñas en `data/sample/`.

## Inicio y cierre de sesión

**Al iniciar** (PowerShell)
```powershell
git checkout main
git pull
git checkout -b p001/03-limpieza
```
Abrir la web de Databricks y revisar en qué paso vamos (ej. `P001.4`).

**Al cerrar**
```powershell
git pull
git add .
git commit -m "tipo(p001): mensaje"
git push
```
Abrir el PR, hacer merge y anotar el siguiente paso.
