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

## Deep Dive

**What must be proven before merge**

The project parses and compiles. Changed models build on realistic data. Their children still work. Tests pass. Style is fine. And the reviewer can see how the data changes. The last is usually missing, and it matters most: a data diff saying "fct_orders: 12 rows changed, total +0.4 percent".

**Slim CI in detail**

Take the manifest of the last production run. dbt build --select state:modified+ --defer --state prod-artifacts. Modified nodes and their descendants are built into the schema of the pull request. References to unmodified parents resolve to production relations. 14 models rather than 800, 4 minutes rather than 70.

**What state:modified sees**

SQL text, configuration, descriptions in some cases, macros used, contracts, seeds. It may select too much if environment-dependent config differs between the production and CI targets, so every model appears modified. Use sub-selectors such as state:modified.body, and the state comparison flag for rendered or unrendered config in newer versions. It may select too little if behavior depends on data or on vars.

**Incremental models in CI**

In the empty CI schema the model is new, thus is_incremental() is false and the incremental path is never tested. Solution: dbt clone first copies production incremental tables (zero-copy where supported), then build runs the incremental path. This is a detail that separates experience from theory.

**--empty and sample**

--empty builds with zero rows: checks SQL, types, contracts, nearly free. Then a smaller build with recent data. Two stages find 80 percent of errors in the first minute.

**Deployment models**

Merge to main starts production run, or schedule picks main. Blue-green: build all in a staging schema, test, swap schemas, so consumers never see partial or failing builds. Requires a platform with swap or views, and storage for both. For critical marts this is the correct answer to "tests run after the table is built".

**Rollback**

Code: revert the commit and run. Data: tables rebuild, incremental tables do not automatically go back. Restore with time travel or backfill the period. Snapshots cannot. So the plan differs by materialization, and you must say this.

**Secrets and untrusted code**

A pull request can contain a macro that prints environment variables or runs a delete. CI for forks must not have production credentials. CI identity: read production (for deferral), write only CI schemas, no grants. Short-lived federation rather than a stored key.

**Cleanup**

Each pull request has schema ci_123. Drop on close and by a nightly job for older than 7 days, with a strict name pattern and dry run. Cost of forgotten schemas is real.

**Concurrency**

One production run at a time per set of models. Cancel an older CI run when a new commit arrives. Two runs on one incremental table produce duplicates.

**Scheduled full checks**

Weekly full refresh of selected models in an audit schema, source freshness, package audit and dbt parse with next version. Slim CI is an optimization, not a proof.

**What will be built?**

```python
prod = {"stg": "a1", "int": "b1", "fct": "c1", "dim": "d1"}
branch = {"stg": "a1", "int": "b2", "fct": "c1", "dim": "d1", "new": "e1"}
children = {"stg": ["int", "dim"], "int": ["fct"], "fct": [], "dim": [], "new": []}
modified = [n for n in branch if prod.get(n) != branch[n]]
build = set(modified)
for n in modified:
    build |= set(children[n])
print(sorted(modified), sorted(build), sorted(set(branch) - build))
```

**Output:** ['int', 'new'] ['fct', 'int', 'new'] ['dim', 'stg']. The last list is read from production by deferral.

**A data diff for the reviewer**

```sql
CREATE OR REPLACE TABLE prod_f AS SELECT * FROM (VALUES (1, 100), (2, 50), (3, 70)) AS t(id, amount);
CREATE OR REPLACE TABLE pr_f AS SELECT * FROM (VALUES (1, 100), (2, 55), (4, 20)) AS t(id, amount);
SELECT COUNT(*) FILTER (WHERE p.id IS NULL) AS added, COUNT(*) FILTER (WHERE n.id IS NULL) AS removed,
    COUNT(*) FILTER (WHERE p.amount <> n.amount) AS changed, SUM(n.amount) - SUM(p.amount) AS total_change
FROM prod_f AS p FULL JOIN pr_f AS n USING (id);
```

**Result:** 1 added, 1 removed, 1 changed, and the total is 45 lower.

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

## Interview Answers in Depth

**Describe your CI for dbt.**

**Strong answer:** Lint and parse, --empty build, then Slim CI with state and defer into a schema per pull request, cloned incremental tables, tests, a data diff as a comment, cleanup. Identity with minimum rights, no secrets for forks. Scheduled full checks cover what Slim CI skips.

**Follow-up: how do you test the incremental path?** Clone production tables first, plus unit tests with is_incremental overridden.

**Trap:** running the complete project for each pull request, or only compiling.

**How do you deploy without users seeing bad data?**

**Strong answer:** Build and test in a separate schema, then swap (blue-green), or write-audit-publish per critical model. On failure the old data remains.

**How do you roll back a wrong incremental change?**

**Strong answer:** Stop runs, revert code, restore the table to the version before or delete and backfill the affected periods, rebuild descendants, and verify totals. I keep retention longer than detection time.

## Links

- CI-CD for Data Pipelines and Schema Changes
- Testing and Deploying DAGs
