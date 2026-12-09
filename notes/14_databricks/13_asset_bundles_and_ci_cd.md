# Asset Bundles and CI-CD

## Summary

Bundles define project resources and deploy them to environments. Databricks now uses the name **Declarative Automation Bundles** for this feature.

## Key Concepts

| Item | Purpose |
|---|---|
| databricks.yml | Bundle configuration |
| Target | Development or production environment |
| Resource | Job, pipeline or other object |
| Artifact | Built package |
| Validate | Check configuration |
| Deploy | Apply a reviewed version |

- Production deployments should use a controlled identity
- Bundles do not replace tests

## Deep Dive

**The unit of deployment**

A bundle (now called Declarative Automation Bundle) contains code, job and pipeline definitions, permissions and target settings in one repository. Deploying makes the workspace equal to the files. Compare with clicking: nobody can review, repeat or roll it back.

**Anatomy**

databricks.yml: name, includes, variables, targets. resources/*.yml: jobs, pipelines, schemas, dashboards and more. src: code. tests. Targets override: dev has mode development, which prefixes names with the user, pauses schedules and allows parallel deployments per person. prod has mode production with checks such as a run_as identity and no personal paths.

**Why development mode pauses schedules**

Otherwise ten developers deploying a job would run it ten times each hour on real data. If you explain this you show practical use.

**Bundles or Terraform?**

Terraform for platform: workspaces, networks, catalogs, external locations, policies, groups. Bundles for project: jobs, pipelines, code. Different life cycles and owners. Two tools managing the same object fight each other, so draw the border.

**Pipeline of checks**

On pull request: format and lint, unit tests without Spark, unit tests with local Spark or Connect, databricks bundle validate, deploy to a test target, run an integration job on small data, compare results, destroy. On merge: deploy to staging, run, approve, deploy to production. Build the wheel once, promote the same artifact, so that what you tested is what runs.

**Identity**

CI authenticates with OIDC federation to a service principal, with no stored token. A separate principal per environment. The production principal deploys, people do not. run_as may be another principal with fewer rights than the deployer.

**Local testing**

Databricks Connect runs DataFrame code on remote compute from an IDE. For unit tests local Spark is enough for most logic, though features such as Unity Catalog functions are missing. Keep platform calls at the edges and logic pure.

**Integration data**

A small fixed dataset in a test catalog: 100 rows covering nulls, duplicates, late and malformed data. Expected outputs stored. Runs in five minutes. Copying production data into tests is a privacy issue.

**Rollback**

Redeploy the previous tag. Data changes are not rolled back: restore tables by version or backfill. Schema changes: expand, migrate, contract, so the old code still works after rollback. The last sentence is the mark of seniority.

**Drift**

Someone changes a production job in the interface at night. The next deploy overwrites it, perhaps removing an urgent fix. Lock editing, or after an emergency write the change back in the repository the same day. Alert on differences.

**Destroy with care**

bundle destroy deletes resources, which may include pipelines owning tables or schemas. Protect production with prevent_destroy-like settings and permissions, and review the plan.

**What differs between targets?**

```python
dev = {"mode": "development", "schedule": "PAUSED", "run_as": "user", "max_workers": 2, "catalog": "dev"}
prod = {"mode": "production", "schedule": "UNPAUSED", "run_as": "sp-prod", "max_workers": 8, "catalog": "prod"}
rules = [("run_as", lambda v: v.startswith("sp-")), ("catalog", lambda v: v == "prod"), ("schedule", lambda v: v == "UNPAUSED")]
print([k for k, ok in rules if not ok(prod[k])], [k for k, ok in rules if not ok(dev[k])])
```

**Output:** [] ['run_as', 'catalog', 'schedule']. Production passes its rules, and the development target would not.

**Expand and contract keeps rollback possible**

```python
def old_code(row):
    return row["amount"]

def new_code(row):
    return row["amount_eur"]

expanded, contracted = {"amount": 10, "amount_eur": 10}, {"amount_eur": 10}
for row in (expanded, contracted):
    try:
        print(new_code(row), old_code(row))
    except KeyError as e:
        print("old code fails:", e)
```

**Output:** 10 10, then old code fails: 'amount'. Remove the old column only when rollback to old code is no longer needed.

## AWS and GCP

| CI-CD | AWS | GCP |
|---|---|---|
| Build | CodeBuild or GitHub Actions | Cloud Build or GitHub Actions |
| Cloud infrastructure | Terraform | Terraform |
| Identity | Federation where supported | Federation where supported |

## Examples

**Python: validate target policy**

```python
targets = {"dev": {"mode": "development", "owner": "me"}, "prod": {"mode": "production", "owner": "service-principal"}}

def errors(name, target):
    if name == "prod" and target["owner"] == "me":
        return ["personal owner"]
    return [] if target["mode"] else ["mode missing"]

print({name: errors(name, target) for name, target in targets.items()})
```

**Output:** {'dev': [], 'prod': []}

**Pytest: test logic before deployment**

```python
def total(rows):
    return sum(row["total"] for row in rows if row["status"] == "paid")

def test_total():
    assert total([{"status": "paid", "total": 20}, {"status": "cancelled", "total": 50}]) == 20
```

**Result:** 1 passed

**Bundle configuration (shortened)**

```text
bundle:
  name: sales

include:
  - resources/*.yml

targets:
  dev:
    mode: development
    default: true
  prod:
    mode: production
```

**CLI**

```text
databricks bundle validate --target dev
databricks bundle deploy --target dev
databricks bundle run daily_sales --target dev
```

## Common Pitfalls

- Deploying an untested branch
- Sharing one production identity with every project
- Putting secrets in bundle files

## Interview Questions

**1. What is a bundle?**

A version-controlled definition of a Databricks project and its resources.

**2. How do targets help?**

They separate environment settings and deployment behavior.

**3. What should CI check?**

Tests, formatting, configuration, permissions and deployment behavior.

## Interview Answers in Depth

**Describe CI/CD for Databricks.**

**Strong answer:** Repository with code, tests and bundle. Pull request: lint, unit tests, validate, deploy to an isolated target, small integration run. Merge: same artifact to staging and production through a federated service principal with approval. Schedules, permissions and compute are in code. Rollback is the previous tag plus a data plan.

**Trap:** exporting notebooks by hand.

**Bundles or Terraform?**

**Strong answer:** Terraform for account and platform, bundles for project resources. One owner per object.

**Follow-up: and permissions on tables?** One place, often Terraform or a grants repository, with drift report.

**How do you test a pipeline without production data?**

**Strong answer:** Synthetic fixtures with difficult cases, unit tests on pure functions, an integration run in a test catalog, data diff against expected output, and a limited shadow run on masked data before release.

## Links

- CI-CD for Data Pipelines and Schema Changes
- Terraform in CI and Best Practices
