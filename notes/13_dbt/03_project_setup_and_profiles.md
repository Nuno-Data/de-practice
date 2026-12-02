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

## Links

- Environments and Package Management
- Secrets Management
