# Continuous Delivery and Deployment

## Summary

Continuous delivery keeps every change **ready to release by an automated pipeline**, with a person deciding when. Continuous deployment releases **every passing change automatically**.

## Key Concepts

| Term | Meaning |
|---|---|
| Pipeline stages | Build, test, deploy to staging, verify, deploy to production |
| Build once | The same artifact moves through all environments |
| Approval gate | Manual or automatic decision before production |
| Promotion | Moving a tested artifact to the next environment |
| Smoke test | Quick check after deployment |
| Feature flag | Turns code on or off without redeploying |

- Delivery: always deployable. Deployment: always deployed
- Separate deploying code from releasing a feature

## Deep Dive

**The deployment pipeline**

A sequence of stages, each giving more confidence at higher cost: commit stage (build, unit tests), acceptance stage (integration and end-to-end on a production-like environment), and production deployment with verification. Every change that passes all stages is a release candidate. In continuous delivery a person or rule decides when to release. In continuous deployment it goes out automatically.

**Build once, deploy many**

The artifact built in the commit stage, identified by version and digest, is the one deployed to every environment. Rebuilding per environment can pull different dependencies and means production runs something never tested. Configuration differs, the artifact does not.

**Deployment and release are different**

Deployment puts code into production. Release exposes behavior to users. Feature flags separate them: code is deployed dark and switched on for internal users, then a percentage, then everyone. For data this can mean writing a new column or table in parallel, and switching consumers when validated. This makes releases reversible in seconds without redeploying.

**Approvals and gates**

Manual approval before production is common in regulated companies. It should check something a machine cannot, and be fast. Automatic gates are better where possible: tests passed, no critical vulnerabilities, error rate of canary below threshold, data diff within tolerance, change window open. Change advisory boards that meet weekly increase batch size and, according to DORA research, do not improve stability.

**Post-deployment verification**

Smoke tests after deploying: the job starts, connections work, one small run succeeds. Then monitoring: error rates, durations, data freshness and tests on the first production run. Automatic rollback if verification fails. A deployment without verification is a hope.

**Delivery for data pipelines**

Code deployment: new DAG version, new dbt project version, new container image. Then the first scheduled run uses it. Questions to answer in the design: does the change need a backfill, does it change schemas, are consumers affected, is there a validation run before switching. Many teams deploy pipeline code continuously but gate schema and backfill changes.

**Orchestrator deployments**

Airflow reads DAG files: deploy by syncing a versioned bundle to the DAGs location or image, not by editing on the server. Avoid changing a DAG while it runs: new task structure applies to new runs. dbt: deploy a version of the project to the scheduler, often a container or the dbt platform's environment. Databricks: bundles deployed by CI to workspaces.

**Release cadence**

Deploying on Friday evening is risky only if deployments are risky. With small changes, automation and rollback, any day works. Still, align risky changes with people available to watch them.

**Change records**

Regulated environments need traceability: which change, approved by whom, deployed when, linked to tests. Generate this from the pipeline automatically, instead of manual change tickets.

**Pipeline stages give increasing confidence**

```python
stages = [("commit", 5, 0.60), ("acceptance", 25, 0.30), ("staging verify", 15, 0.08)]
caught, minutes = 0.0, 0
for name, mins, share in stages:
    minutes += mins
    caught += share
    print(name, minutes, round(caught, 2))
```

**Output:** commit 5 0.6, acceptance 30 0.9, staging verify 45 0.98. Illustrative shares of problems caught: early stages are cheap and catch most.

**Automatic rollback on failed verification**

```python
def deploy(new, current, smoke_ok):
    active = new
    if not smoke_ok(new):
        active = current
    return active

print(deploy("1.5.0", "1.4.3", lambda v: v != "1.5.0"), deploy("1.5.1", "1.4.3", lambda v: True))
```

**Output:** 1.4.3 1.5.1. The failed version is replaced at once by the last good one.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Delivery pipeline | CodePipeline | Cloud Deploy |
| Approvals | Manual approval action | Cloud Deploy approvals |
| Feature flags | AppConfig | Firebase Remote Config, third party |

## Examples

**Python: promote one artifact**

```python
artifact = "pipeline-1.4.0.whl"
stages = ["dev", "staging", "prod"]
results = {"dev": True, "staging": True}
deployed = []
for s in stages:
    deployed.append((s, artifact))
    if not results.get(s, True):
        break
print(deployed)
```

**Output:** the same file pipeline-1.4.0.whl goes to dev, staging and prod

**Python: approval gate**

```python
def can_deploy(env, tests_passed, approvals, change_freeze):
    if not tests_passed or change_freeze:
        return False
    return approvals >= 1 if env == "prod" else True

print(can_deploy("staging", True, 0, False), can_deploy("prod", True, 0, False), can_deploy("prod", True, 1, True))
```

**Output:** True False False

**Python: feature flag for a new calculation**

```python
flags = {"new_revenue_logic": False}

def revenue(total, tax):
    return round(total / (1 + tax), 2) if flags["new_revenue_logic"] else total

print(revenue(123.0, 0.23))
flags["new_revenue_logic"] = True
print(revenue(123.0, 0.23))
```

**Output:** 123.0 then 100.0. The code is deployed before the logic is switched on.

## Common Pitfalls

- Rebuilding for each environment
- Manual production steps outside the pipeline
- No smoke test after deployment
- Approvals that are rubber stamps

## Interview Questions

**1. Delivery or deployment?**

Delivery: every change can be released by a decision. Deployment: every passing change is released automatically.

**2. Why build once?**

So production runs exactly what was tested.

**3. What is a feature flag for?**

To deploy code safely and release or roll back behavior without a new deployment.

## Interview Answers in Depth

**Walk me through how a change reaches production in your pipeline.**

**Strong answer:** Pull request with CI checks and review, merge to main, build a versioned artifact once, deploy to staging, run integration and data tests, approval gate or automatic gate, deploy the same artifact to production, smoke test and monitor the first run, rollback automatically if it fails.

**Follow-up: what about schema changes?** Expand and contract, so code and schema can be deployed separately.

**Continuous delivery or deployment for data pipelines?**

**Strong answer:** Continuous deployment for most code changes with strong tests, and a gate for changes that need backfills or breaking schema changes.

**Trap:** saying data is too special to automate.

**Do manual approvals make releases safer?**

**Strong answer:** Only if they check something meaningful quickly. Slow approval boards increase batch size and risk. Automated gates and small changes are safer.

## Links

- Rollbacks and Deployment Strategies
- Artifacts, Versioning and Releases
