# Project Setup and Profiles

## Summary

A dbt project stores code and settings. A profile selects **where and how it connects**. Keep credentials outside Git.

## Key Concepts

| File | Purpose |
|---|---|
| dbt_project.yml | Project settings |
| profiles.yml | Connection targets |
| models | SQL models |
| seeds | Small CSV data |
| tests | Custom data tests |
| macros | Reusable Jinja |

- A **target** is one environment in a profile
- Environment variables can supply secrets

## Deep Dive

**Two files, two responsibilities**

dbt_project.yml belongs to everyone and says what the project is: name, folders, defaults. profiles.yml belongs to a person or environment and says how to connect. The link is the profile name. The first is in Git. The second has credentials or refers to environment variables, and is never committed with secrets.

**Targets**

Each profile has outputs such as dev, ci and prod, with default target. dbt build --target prod changes database, schema and threads without changing models. Production credentials must not be on laptops at all. Then no mistake with a target can harm.

**How schema names are made**

By default a custom schema is appended: target schema plus custom schema. With target schema dbt_ana and +schema: marts you get dbt_ana_marts. People expect marts and are surprised. In production teams override the macro generate_schema_name, so prod uses marts and dev keeps the prefix. That is one of the most frequent practical questions about dbt.

**Configuration order**

Settings come from dbt_project.yml by folder, from a YAML properties file, or from config() inside the model. The most specific wins, so config() in the file over YAML over project. Tags and meta are combined. Put common defaults in the project, exceptions near the model.

**Variables and environment variables**

var() is a project input, given by --vars or defaults. env_var() reads the environment and is right for secrets and per-environment names. Variables beginning DBT_ENV_SECRET_ are hidden from logs and may be used only in profiles and packages. Avoid many vars: each changes compiled SQL and can break state comparison and partial parsing.

**Threads**

The number of models run at once. 4 is a safe start, 8 to 16 for a large warehouse. More threads with a small warehouse only moves waiting into the queue. Measure total time at 4, 8 and 16, and stop where it does not improve.

**Development schemas**

One schema per developer, for example dbt_ana, so people do not overwrite each other. Limit data in development: a condition on target.name that reads three days, or --sample in newer versions, or --empty to check only SQL and schema. Clean schemas that nobody used for 30 days.

**Hooks and grants**

on-run-start, pre-hook and post-hook run SQL around. Use the grants config rather than hooks for permissions, because it is declarative. Hooks that write data hide logic from lineage.

**Query comments and tags**

dbt adds a comment with node name to every query. Set query tags or labels too, with team and run ID. Then the warehouse bill can be grouped by model.

**Debugging order**

dbt debug checks files and connection. dbt parse checks project. dbt compile shows SQL in target/compiled. dbt ls shows what a selector means without running. Logs are in logs/dbt.log. When someone says "dbt fails", these four commands separate causes in a minute.

**Reproducibility**

requirements with exact versions of core and adapter, package-lock.yml, and a container. A project that works only on one laptop has no setup.

**Environment-aware limit: models/recent.sql**

```text
select i as id, date '2026-01-01' + cast(i as integer) as day
from range(10) as t(i)
{% if target.name == 'dev' %}
where i < 3
{% endif %}
```

**Build and count in the dev target**

```text
dbt debug
dbt build
```

```sql
select count(*), max(day) from recent;
```

**Result:** 3 rows and 2026-01-03. Another target name would keep all 10 rows.

**How the default schema name is built**

```python
def default_schema(target_schema, custom=None):
    return target_schema if custom is None else f"{target_schema}_{custom}"

def prod_rule(target, target_schema, custom=None):
    return custom if target == "prod" and custom else default_schema(target_schema, custom)

print(default_schema("dbt_ana", "marts"), prod_rule("prod", "analytics", "marts"), prod_rule("dev", "dbt_ana", "marts"))
```

**Output:** dbt_ana_marts marts dbt_ana_marts

## AWS and GCP

| Connection | AWS | GCP |
|---|---|---|
| Warehouse | Redshift profile | BigQuery profile |
| Identity | IAM where supported | Service account or Workload Identity |
| Secret | Secrets Manager | Secret Manager |

## Examples

**Project: dbt_project.yml**

```text
name: notes
version: "1.0.0"
config-version: 2
profile: notes

models:
  notes:
    +materialized: table
```

**Local profile: profiles.yml**

```text
notes:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: notes.duckdb
      threads: 2
```

**Model: models/setup_check.sql**

```text
select '{{ target.name }}' as target_name, '{{ target.type }}' as adapter
```

```text
dbt debug
dbt build
```

```sql
select * from setup_check;
```

**Result:** dev, duckdb

**Snowflake profile using environment variables**

```text
notes:
  target: prod
  outputs:
    prod:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_USER') }}"
      private_key_path: "{{ env_var('SNOWFLAKE_PRIVATE_KEY_PATH') }}"
      role: "{{ env_var('SNOWFLAKE_ROLE') }}"
      warehouse: "{{ env_var('SNOWFLAKE_WAREHOUSE') }}"
      database: ANALYTICS
      schema: PROD
```

## Common Pitfalls

- Committing credentials
- Using one shared development schema
- Running against an unexpected target

## Interview Questions

**1. Project or profile?**

The project contains models and settings. The profile contains connections.

**2. What is a target?**

A named connection environment.

**3. How do you protect credentials?**

Use environment variables, managed identity or a secret manager.

## Interview Answers in Depth

**How do you separate development and production in dbt?**

**Strong answer:** Same code, different targets: own schema per developer, temporary schema per pull request, production written only by the deployment identity. Credentials come from secrets. A macro controls schema names. Development reads limited data or defers to production relations.

**Follow-up: what prevents a person running prod locally?** They have no production write permission.

**Why is my table in dbt_ana_marts and not marts?**

**Strong answer:** The default generate_schema_name joins target schema and custom schema, to protect developers from writing in shared schemas. I override it for production and keep the prefix in development.

**Trap:** removing the prefix everywhere.

**Where do you put secrets?**

**Strong answer:** In a secret manager, injected as environment variables, or no secret at all through federation. Never in Git, and I rotate what was ever committed.

## Links

- Environments and Package Management
- Secrets Management
