# Project Template

## Goal

Use the same template for every project so each one is complete and easy to explain. A project is finished when someone else can **clone it, run it with one or two commands, see tests pass, and understand the design from the README**. The template below is also the structure of the project pages in this section: goal, architecture, tech stack, steps, challenges and lessons.

**Goal statement template**

- Problem: who needs which data and why
- Questions the data must answer, for example "daily revenue by product category"
- Requirements in numbers: volume, freshness, history, quality
- Out of scope: what this project deliberately does not do

## Architecture

**Repository layout**

| Path | Contents |
|---|---|
| README.md | Goal, architecture diagram, how to run, decisions, results, lessons |
| src/ingest/ | Extraction code (API clients, producers, CDC consumers) |
| src/transform/ or dbt/ | SQL or Spark transformations |
| tests/ | Unit tests and data tests |
| orchestration/ | DAGs or workflow definitions |
| infra/ | Terraform or other infrastructure as code |
| docker-compose.yml | Local services such as Postgres, Kafka or Airflow |
| .github/workflows/ | CI: lint, tests, build |
| Makefile or justfile | Short commands: setup, test, run |
| .env.example | Names of required settings, never real values |

**Architecture diagram**

- Draw the flow left to right: sources, ingestion, raw, transform, serve
- Show orchestration, monitoring and security along the bottom
- Export as PNG or Mermaid in the README

## Tech Stack

| Need | Local option | AWS | GCP |
|---|---|---|---|
| Storage | Local files, MinIO | S3 | Cloud Storage |
| Warehouse | DuckDB, Postgres | Redshift, Athena | BigQuery |
| Transformation | dbt, Spark local | Glue, EMR | Dataflow, Managed Spark |
| Orchestration | Airflow in Docker, Dagster | MWAA | Managed Airflow |
| Streaming | Kafka in Docker | MSK, Kinesis | Managed Kafka, Pub/Sub |
| CI | GitHub Actions | CodeBuild | Cloud Build |

## Steps

1. Write the goal, questions and requirements in the README first.
1. Create the repository skeleton, .gitignore and .env.example.
1. Build ingestion for one source and store raw data unchanged.
1. Add transformations and data tests, then orchestration.
1. Add CI, then optional cloud deployment with Terraform.
1. Measure runtime, volume and cost, and write results and lessons.

**Shell: create the skeleton**

```bash
mkdir -p demo/src/ingest demo/dbt demo/tests demo/orchestration demo/infra demo/.github/workflows
cd demo
printf '.env\n__pycache__/\n*.duckdb\n.terraform/\n*.tfstate*\n' > .gitignore
printf 'API_URL=\nWAREHOUSE_PATH=\n' > .env.example
git init -q && git add -A && git commit -qm "Project skeleton"
find . -path ./.git -prune -o -type d -print | sort | tail -n +2 | tr '\n' ' '; echo
git ls-files
```

**Output:** ./.github ./.github/workflows ./dbt ./infra ./orchestration ./src ./src/ingest ./tests, then .env.example and .gitignore. Git does not track empty folders: they appear in the repository once they contain files.

## Challenges and Lessons

- Write the README while you build, not at the end, or decisions are forgotten
- Keep configuration out of code: environment variables and config files
- Make every run idempotent from the start; it is hard to add later
- Pin versions (requirements file or lock file, Docker image tags)
- Keep the first version local and cheap; cloud is an extension

## Links

- Portfolio and README Checklist
- Project Structure and Packaging
- Git Fundamentals
