# Environments: Dev, Test, Prod

## Summary

Separate environments let you **change and test without risking production**. They must be similar enough that tests mean something, and isolated enough that mistakes stay contained.

## Key Concepts

| Environment | Purpose | Data |
|---|---|---|
| Development | Build and try | Small, synthetic or masked |
| Test or CI | Automated checks | Fixtures, small samples |
| Staging or pre-production | Final check like production | Masked copy or production-like volume |
| Production | Real users | Real data |

- Same code and infrastructure definitions everywhere, only configuration differs
- Separate accounts, projects or subscriptions for production
- Data in development: synthetic or masked, never raw personal data

## Deep Dive

**Why environments differ for data**

For applications, staging is a copy of the code with test data. For data platforms the data itself is the hard part: tests in an environment with ten rows miss performance problems, skew, and real edge cases, while copying production data brings cost and privacy risk. The design question is how to get realistic data into non-production safely.

**Isolation levels**

Separate cloud accounts or projects per environment give the strongest isolation: separate IAM, quotas, billing, network. Within a warehouse, separate databases or schemas per environment are common and cheaper, but permissions must be designed carefully. For dbt, each developer often has a personal schema (dbt_ana), CI uses a schema per pull request, and production uses its own. The rule: development credentials must not be able to write to production.

**Data for development**

Options from safest to most realistic. Synthetic data generated from schemas and distributions: safe, but misses real oddities. Masked or tokenized copies of production: realistic, needs a reliable masking pipeline. Samples of production with masking: smaller and cheaper. Zero-copy clones or deferral to production for reading: cheap and realistic, but access control must allow read-only production access for that purpose, and personal data must still be protected by policies. Choose per data sensitivity.

**Zero-copy techniques**

Snowflake zero-copy clones, BigQuery table clones and snapshots, Databricks shallow clones, Iceberg branches, Delta time travel. They create a new table that shares files with the original until changes are made, so CI can test on full-size data cheaply. dbt's defer reads unchanged models from production instead of rebuilding them.

**Configuration**

Twelve-factor principle: configuration in the environment, not in code. Use environment variables, profile files or parameter stores. The same artifact runs everywhere with different configuration. Avoid if env == "prod" branches spread through code: they create paths that are only tested in production.

**Parity**

Same engine versions, same infrastructure modules, same pipeline definitions. Differences allowed: size, schedules, alert routing, data. Drift happens when someone changes production manually: infrastructure as code with drift detection keeps parity.

**Ephemeral environments**

Create a full environment per pull request (schemas, sometimes infrastructure), run tests, destroy it after merge. This avoids queues for a shared test environment and conflicts between developers. Cost control: automatic cleanup and time limits.

**Promotion and data**

Code moves from dev to prod by the pipeline. Data does not move backward from prod to dev without masking. Data definitions (schemas, contracts) move with code. Backfills run in production with the new code after deployment, not by copying data from staging.

**Who can do what**

Developers: full rights in development, read in staging, no direct write in production. Deployment identity: write in production. Break-glass for incidents. This is both a security and a reliability control.

**Personal schemas and CI schemas**

```python
def target_schema(env, user=None, pr=None):
    if env == "dev":
        return f"dbt_{user}"
    if env == "ci":
        return f"ci_pr_{pr}"
    return "analytics"

print(target_schema("dev", user="ana"), target_schema("ci", pr=412), target_schema("prod"))
```

**Output:** dbt_ana ci_pr_412 analytics

**Deterministic masking keeps joins in a copy**

```sql
CREATE TABLE prod_customers AS SELECT * FROM (VALUES (1, 'ana@example.com'), (2, 'rui@example.com')) AS t(id, email);
CREATE TABLE dev_customers AS SELECT id, 'user_' || substr(md5(email || 'dev-salt'), 1, 8) || '@example.invalid' AS email FROM prod_customers;
SELECT COUNT(DISTINCT email) = 2 AS still_unique, bool_and(email LIKE '%@example.invalid') AS no_real_email FROM dev_customers;
```

**Result:** true and true. Same person, same fake value, so joins and uniqueness tests still work.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Isolation | Separate accounts in an organization | Separate projects in folders |
| Configuration | Parameter Store, Secrets Manager | Secret Manager, environment variables |
| Data copy | Redshift data sharing, S3 replication | BigQuery dataset copy, table clones |

## Examples

**Python: configuration per environment**

```python
base = {"warehouse": "wh", "threads": 4, "alerts": False}
overrides = {"prod": {"threads": 16, "alerts": True}, "dev": {"threads": 2}}

def config(env):
    return {**base, **overrides.get(env, {}), "schema": f"analytics_{env}"}

print(config("dev"), config("prod"), sep="\n")
```

**Output:** dev has 2 threads, no alerts, schema analytics_dev. prod has 16 threads, alerts on, schema analytics_prod.

**SQL: a zero-copy style development sample**

```sql
CREATE TABLE prod_orders AS SELECT range AS id, range % 100 AS customer_id, range * 1.5 AS amount FROM range(100000);
CREATE TABLE dev_orders AS SELECT * FROM prod_orders USING SAMPLE 1 PERCENT (bernoulli, 42);
SELECT COUNT(*) BETWEEN 800 AND 1200 AS about_one_percent FROM dev_orders;
```

**Result:** true. A repeatable 1 percent sample with a fixed seed.

**Python: guard against running in the wrong environment**

```python
def drop_table(env, confirm=False):
    if env == "prod" and not confirm:
        return "refused: production needs explicit confirmation"
    return f"dropped in {env}"

print(drop_table("dev"), "|", drop_table("prod"))
```

**Output:** dropped in dev | refused: production needs explicit confirmation

## Common Pitfalls

- Staging that differs from production in important ways
- Developers with write access to production data
- Real personal data copied to development
- Configuration hard-coded per environment in code

## Interview Questions

**1. Why separate accounts or projects for production?**

Strong isolation of permissions, quotas, cost and mistakes.

**2. What data do you use in development?**

Synthetic, masked or sampled data, with no unmasked personal data.

**3. How do you keep environments alike?**

One set of infrastructure code and pipeline definitions, with differences only in configuration.

## Interview Answers in Depth

**How would you set up environments for a dbt and Airflow platform?**

**Strong answer:** Separate projects or accounts for production. Developers work in personal schemas with sampled or masked data and defer to production for unchanged models. CI builds each pull request in its own schema and drops it after. Staging runs the full DAG on production-like data before release. Same code and infrastructure modules everywhere, configuration per environment.

**Follow-up: how do you test performance?** Zero-copy clones of production tables in staging, so volumes are real.

**Can developers read production data?**

**Strong answer:** Only through governed, read-only access with masking of sensitive columns, never write access. Most work uses masked or synthetic data.

**Trap:** copying raw production data with personal information to development.

**What is configuration drift?**

**Strong answer:** Environments diverging because of manual changes. Infrastructure as code with plan checks and drift detection prevents it.

## Links

- Workspaces and Environments
- PII: Masking, Tokenization, Anonymization
