# Docker Compose

## Summary

Docker Compose **defines a multi-container application in one YAML file** and starts it with one command. It is the standard way to run a local data stack: database, Kafka, Airflow, MinIO and your job, with networks and volumes created automatically.

## Key Concepts

| Key | Purpose |
|---|---|
| services | Containers to run, with image or build |
| ports | Published ports |
| volumes | Named volumes and bind mounts |
| environment, env_file | Configuration |
| depends_on | Start order, optionally waiting for healthy services |
| healthcheck | Command that marks a service healthy |
| profiles | Optional groups of services |
| secrets | Files mounted at /run/secrets |

- docker compose up -d starts everything, down stops and removes containers (add -v to delete volumes)
- Compose creates a network where services reach each other by service name
- The old top-level version key is obsolete in the current Compose specification
- Compose is for development and tests, not for production clusters

## Deep Dive

**Where Compose fits**

Compose shines in two places: a local development stack that new team members start with one command, and integration tests in CI that need real services. A typical data engineering compose file contains Postgres as a source, MinIO as S3-compatible storage, Kafka with a schema registry, an Airflow instance, and the job being developed. Everything is defined in version control, so environments stop drifting between developers.

**Startup ordering and readiness**

depends_on alone only orders container creation: the database container started, not the database ready. Add a healthcheck to the dependency and use condition: service_healthy, or service_completed_successfully for one-off setup containers such as migrations or bucket creation. Applications should still retry connections, because in production nothing guarantees order. A healthcheck example for Postgres is pg_isready, for Kafka a topic list command.

**Configuration and overrides**

Compose reads a .env file for variable substitution in the YAML, and env_file sets container environment variables. Multiple files merge: compose.yaml plus compose.override.yaml (loaded automatically) for local tweaks, or -f compose.ci.yaml for CI. Profiles let one file contain optional services (docker compose --profile kafka up). include pulls in other compose files, useful for shared stacks.

**Secrets**

Compose secrets mount files under /run/secrets, and many official images accept _FILE variables (POSTGRES_PASSWORD_FILE) to read them. Keep the secret files out of Git with .gitignore, and use fake values for local development. Never commit a .env with real credentials.

**Development workflow**

Bind-mount the source directory so code changes apply without rebuilding. Compose watch can sync files or rebuild on change. docker compose run --rm etl pytest runs a one-off command in the service's environment. docker compose logs -f follows output. docker compose down stops everything, -v also deletes volumes, which resets databases (useful, but destructive).

**Integration tests with Compose**

In CI: compose up -d --wait (waits for healthchecks), seed test data, run the pipeline, assert on outputs, compose down -v. Testcontainers is an alternative that starts containers from test code, giving each test suite a fresh service. Both catch problems unit tests miss: SQL dialects, drivers, permissions, serialization.

**Compose and production**

Compose runs on one host and has no scheduling across machines, no self-healing beyond restart policies, and no rolling updates. For production use Kubernetes, ECS or Cloud Run. Tools exist to convert compose files, but the result usually needs rework; treat the compose file as development documentation of the system's parts.

**Resource limits locally**

A full data stack can need many gigabytes of memory. Set memory limits per service so one runaway container does not freeze the laptop, and increase Docker Desktop's VM memory when needed.

**Merging compose files**

```python
base = {"etl": {"image": "etl:dev", "environment": {"LOG_LEVEL": "INFO", "DB_HOST": "postgres"}}}
ci = {"etl": {"environment": {"LOG_LEVEL": "DEBUG"}}}

def merge(a, b):
    return {k: merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v for k, v in {**a, **b}.items()}

print(merge(base, ci))
```

**Output:** {'etl': {'image': 'etl:dev', 'environment': {'LOG_LEVEL': 'DEBUG', 'DB_HOST': 'postgres'}}}. Override files change only what they mention.

**Retry until the dependency is ready**

```python
ready_after = 3
attempts = 0
while True:
    attempts += 1
    if attempts >= ready_after:
        print("connected after", attempts, "attempts")
        break
    wait = min(2 ** attempts, 30)
```

**Output:** connected after 3 attempts. Applications should retry with backoff even when Compose orders startup.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Run multi-container apps in production | ECS task definitions, EKS | Cloud Run (multi-container services), GKE |
| Local emulators | LocalStack (third party), DynamoDB Local | Pub/Sub, Bigtable, Firestore emulators |

## Examples

**compose.yaml: Postgres and an ETL job (not run here)**

```text
services:
  postgres:
    image: postgres:17
    environment:
      POSTGRES_DB: shop
      POSTGRES_PASSWORD_FILE: /run/secrets/pg_password
    secrets: [pg_password]
    volumes: [pgdata:/var/lib/postgresql/data]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      retries: 10
  etl:
    build: .
    environment:
      DB_HOST: postgres
    depends_on:
      postgres:
        condition: service_healthy
volumes:
  pgdata:
secrets:
  pg_password:
    file: ./secrets/pg_password.txt
```

**Python: start order from depends_on**

```python
from graphlib import TopologicalSorter

deps = {"etl": {"postgres", "kafka"}, "kafka": set(), "postgres": set(), "dashboard": {"etl"}}
print(list(TopologicalSorter(deps).static_order())[-2:])
```

**Output:** ['etl', 'dashboard']. Databases start first, the job after them, the dashboard last.

**Python: started is not ready**

```python
events = [(0, "postgres started"), (4, "postgres ready"), (1, "etl connects")]
ready_at = 4
print("fails" if 1 < ready_at else "works", "| with service_healthy etl waits until", ready_at)
```

**Output:** fails | with service_healthy etl waits until 4

## Common Pitfalls

- depends_on without a health condition, so the job connects before the database is ready
- Committing a .env file with real passwords
- docker compose down -v deleting data you wanted to keep
- Using Compose files as production deployment

## Interview Questions

**1. What is Docker Compose for?**

Defining and running several containers together, mainly for local development and integration tests.

**2. How do you make a service wait for a database?**

A healthcheck on the database and depends_on with condition service_healthy, plus retries in the application.

**3. How do services find each other?**

By service name on the network Compose creates.

## Interview Answers in Depth

**How do you give a new team member a working local data stack?**

**Strong answer:** A compose file in the repository with the sources, storage, Kafka and orchestrator the project uses, healthchecks and depends_on conditions, seed scripts, fake secrets, and a make target or README with one command. The same file powers integration tests in CI.

**Follow-up: what about cloud-only services like BigQuery?** Emulators where they exist, DuckDB or Postgres as stand-ins for logic tests, and a real development project for the rest.

**Why does my job fail when started with Compose but works when I start it later?**

**Strong answer:** It starts before the database is ready. Add a healthcheck with condition service_healthy and connection retries.

**Trap:** adding sleep 30 to the entrypoint.

**Would you use Compose in production?**

**Strong answer:** No, it is single-host without real orchestration. I would use Kubernetes, ECS or Cloud Run.

## Links

- Volumes and Networking
- Unit and Integration Testing for Pipelines
