# Deployment, CI and Slim CI

## Summary

Deployment should build a reviewed version in a controlled environment. **Slim CI** builds changed resources and needed dependents by comparing with a saved manifest.

## Key Concepts

| Step | Purpose |
|---|---|
| Parse and lint | Catch structural problems |
| Build | Run models and tests |
| State comparison | Find changes |
| Defer | Use existing upstream relations |
| Publish artifacts | Support future comparison |
| Rollback | Return to a safe version |

- Slim CI can miss unselected problems, so schedule broader builds
- Never expose production credentials to untrusted pull requests

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| CI | CodeBuild or GitHub Actions | Cloud Build or GitHub Actions |
| Artifacts | S3 | Cloud Storage |
| Scheduled build | MWAA or EventBridge | Managed Airflow or Cloud Scheduler |
| Identity | Short-lived IAM role | Workload Identity Federation |

## Examples

**Base model: models/base.sql**

```text
select 1 as id, 50 as total
```

**Final model: models/final.sql**

```text
select id, total * 2 as total from {{ ref('base') }}
```

**Quality rules: models/quality.yml**

```text
version: 2
models:
  - name: final
    columns:
      - name: id
        data_tests: [unique, not_null]
```

**Build and inspect artifacts**

```text
dbt parse
dbt build
dbt ls --select final+
```

```sql
select * from final;
```

**Result:** 1, 100

**Compare with a saved production manifest**

```text
dbt build --select state:modified+ --defer --state prod-artifacts --fail-fast
```

**GitHub Actions outline**

```text
name: dbt
on: [pull_request]
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: pip install -r requirements.txt
      - run: dbt build
```

## Common Pitfalls

- Running pull requests in the production schema
- Trusting an old manifest
- Building only changed models without checking downstream effects
- Having no rollback

## Interview Questions

**1. What is Slim CI?**

CI that selects modified resources and relevant dependents from saved state.

**2. What does defer do?**

It can use existing relations for unselected upstream resources.

**3. How do you deploy safely?**

Review, test, isolate, use short-lived access, monitor and prepare rollback.

## Links

- CI-CD for Data Pipelines and Schema Changes
- Testing and Deploying DAGs
