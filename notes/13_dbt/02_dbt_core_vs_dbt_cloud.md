# dbt Core vs dbt Cloud

## Summary

Choose between **self-managed dbt and the managed dbt platform** from operations, governance, scheduling and team needs. Product and engine names have changed, so check the version in use.

## Key Concepts

| Area | Self-managed dbt | Managed dbt platform |
|---|---|---|
| Runtime | Your machine or CI | Managed service |
| Scheduling | Your orchestrator | Platform jobs |
| Development | Local editor | Hosted and local options |
| Governance | Your controls | Platform features |
| Cost | Infrastructure and labor | Subscription plus compute |

- **dbt Cloud** is now part of the dbt platform naming
- dbt v2 uses the names dbt for the former Fusion distribution and dbt OSS for Core v2
- Examples in this section were tested with dbt Core 1.12 and DuckDB

## Deep Dive

**The question behind the question**

An interviewer who asks Core or Cloud wants to know whether you can evaluate build or buy. Features are easy to read. The argument is who operates scheduling, CI, logs, permissions, documentation hosting and upgrades, and what their time costs.

**What you must build around Core**

A container with pinned versions. An orchestrator job. Secrets. Storage for artifacts. A CI workflow with temporary schemas and cleanup. Hosted docs with login. Alerts with owner. Development environments for analysts. Each is perhaps two to five days, then maintenance. Teams that already have Airflow and CI have half of it.

**What the platform gives**

Browser development, scheduled jobs, CI triggered by pull requests with deferral, artifacts and docs, semantic layer service, permissions, hosted lineage and cross-project references. You pay per developer seat and usage. Analysts without local tools profit most.

**Break-even**

10 seats at an illustrative 100 per month is 12,000 per year. If self-managing needs 10 percent of an engineer at 80,000, that is 8,000 plus infrastructure. With 3 seats the platform is cheaper, with 40 seats self-management may be. The example shows it. Use your own numbers, since prices change.

**Engines and versions**

There is now more than one engine: the Python based Core 1.x line, and a newer engine written in Rust (known as Fusion) that parses much faster and understands SQL. Not every adapter and package is supported by both, and licenses differ. In an interview state which version you used, and that you would check adapter, package and license before moving.

**Why SQL understanding matters**

Classic dbt treats SQL as text with Jinja. It does not know columns. An engine that parses SQL can find a missing column before the warehouse does, rename through the project and give column lineage. SQLMesh and Fusion work in this direction.

**Migration between both**

The project is the same files. What differs: connections instead of profiles.yml, environment variables, jobs, and packages. Moving from platform to Core means recreating jobs and CI. Keep logic out of platform job settings: put it in selectors.yml and the project.

**Hybrid**

Develop in the platform and run production in Airflow with Core, or orchestrate platform jobs through the API. Two systems with different dbt versions is the usual failure: pin both.

**Airflow integration styles**

One task that runs dbt build is simple, with one log, and retry repeats all (use dbt retry). One task per model (for example with Cosmos) gives visibility and retry per model, with overhead for 800 tasks and parsing. A middle: one task per domain selector.

**Upgrade discipline**

Pin Core and adapter. Read the changelog. Run the full project in CI on the new version and compare compiled SQL and row counts of important models. Fix deprecations as they appear and not at the last moment.

**Break-even by seats**

```python
def yearly(seats, seat_month=100, fte=0.10, salary=80_000, infra=1_500):
    return seats * seat_month * 12, round(fte * salary + infra)

for seats in (3, 10, 40):
    managed, own = yearly(seats)
    print(seats, managed, own, "managed" if managed < own else "own")
```

**Output:** 3 3600 9500 managed, then 10 12000 9500 own, then 40 48000 9500 own. Own cost also grows with more people in reality.

**One task or many in the orchestrator**

```python
models, failed, minutes_each, overhead_s = 200, 1, 1.5, 12
rerun_all = models * minutes_each
per_task_overhead = models * overhead_s / 60
print(rerun_all, failed * minutes_each, per_task_overhead)
```

**Output:** 300.0 1.5 40.0. Model-minutes to repeat all, to repeat one, and the extra task-start minutes of one task per model.

## AWS and GCP

| Self-managed job | AWS | GCP |
|---|---|---|
| Run | ECS, MWAA or CodeBuild | Cloud Run jobs, Managed Airflow or Cloud Build |
| Store artifacts | S3 | Cloud Storage |
| Secrets | Secrets Manager | Secret Manager |

## Examples

**The same project can be used by different compatible engines**

```text
select 1 as id, 'portable project' as label
```

```text
dbt build
```

```sql
select label from compatibility;
```

**Result:** portable project

**Python: compare operating effort**

```python
weights = {"low_operations": 5, "custom_control": 3}
choices = {"self-managed": {"low_operations": 2, "custom_control": 5}, "managed": {"low_operations": 5, "custom_control": 3}}
print({name: sum(weights[key] * values[key] for key in weights) for name, values in choices.items()})
```

**Output:** {'self-managed': 25, 'managed': 34} with these example priorities

## Common Pitfalls

- Comparing only license price
- Assuming every engine supports every adapter and feature
- Upgrading production without testing the project

## Interview Questions

**1. When would you self-manage dbt?**

When control and existing operations justify the work.

**2. What does a managed platform add?**

Hosted execution, scheduling, development and governance features.

**3. Why record the engine version?**

Features, behavior and adapter support can differ.

## Interview Answers in Depth

**dbt Core or the dbt platform for a team of eight?**

**Strong answer:** I ask about existing CI and orchestration, how technical the analysts are, security rules and budget. With mature engineering I may self-manage. With analysts and no platform team, I would buy. I compare total cost including maintenance, and keep selectors and logic in the repository so the choice is reversible.

**Trap:** "Core because it is free".

**How do you run dbt from Airflow?**

**Strong answer:** In an isolated container with pinned versions. Either one task with selector and dbt retry, or a task per model or group for visibility. I save artifacts, pass a run ID in the query comment, and make sure two runs never build the same models at once.

**Follow-up: how do you avoid overlapping?** max_active_runs of 1 or a lock, plus separate schemas for CI.

**What would you check before a new engine?**

**Strong answer:** Adapter and materialization support, packages, Jinja differences, license, and equality of compiled SQL and results in a parallel run.

## Links

- Deployment, CI and Slim CI
- Trade-offs and Decision Records
