-- =====================================================================
-- p001 · Online retail sales — Unity Catalog setup (step P001.0)
-- ---------------------------------------------------------------------
-- Creates the catalog, the three medallion schemas and the volume
-- where 01_ingestion downloads the raw source file (landing zone).
-- This is one-time infrastructure, not a job task: in a company it
-- would be created by the platform team (Terraform / Asset Bundles).
--
-- Idempotent: every statement uses IF NOT EXISTS, so running this
-- file again changes nothing and never fails on existing objects.
--
-- Where to run it: Databricks web UI → SQL Editor (warehouse:
-- Serverless Starter), or a notebook cell with %sql.
-- =====================================================================

CREATE CATALOG IF NOT EXISTS pipelines;

CREATE SCHEMA IF NOT EXISTS pipelines.p001_bronze;
CREATE SCHEMA IF NOT EXISTS pipelines.p001_silver;
CREATE SCHEMA IF NOT EXISTS pipelines.p001_gold;

-- Managed volume for the raw files (landing zone of the bronze layer)
CREATE VOLUME IF NOT EXISTS pipelines.p001_bronze.raw_files;

-- Check
SHOW SCHEMAS IN pipelines;
SHOW VOLUMES IN pipelines.p001_bronze;
