# Rollbacks and Deployment Strategies

## Summary

Deployment strategies limit **how many users a bad change can hurt** and how fast you recover. Rollback returns to the last good version. For data, recovery also means repairing data already written.

## Key Concepts

| Strategy | How | Trade-off |
|---|---|---|
| Recreate | Stop old, start new | Simple, downtime |
| Rolling | Replace instances in batches | No downtime, mixed versions for a while |
| Blue-green | Two environments, switch traffic | Fast rollback, double resources |
| Canary | Small share first, then more | Early warning, needs metrics |
| Feature flag | Turn behavior on per group | Fine control, flag debt |
| Roll forward | Fix with a new release | Needed when rollback is unsafe |

- Database and data changes often cannot simply be rolled back
- Table formats allow restoring a table to an earlier version

## Deep Dive

**Plan the recovery before the release**

Every release should answer: how do we notice it is bad, how fast can we go back, and what happens to data written in between. If the answer is "we redeploy the old version and hope", the release is risky. Recovery time is a DORA metric because it determines how much harm a failure causes.

**Strategies in detail**

Rolling replaces instances gradually, so old and new versions run together: both must be compatible with the same schema and messages. Blue-green keeps two full environments, switches traffic at once, and switches back in seconds: costly but simple to reason about. Canary sends a small share of traffic, users or partitions to the new version, compares metrics with the baseline, and increases in steps: needs good metrics and automated analysis. Shadow (dark launch) runs the new version on copied traffic without serving results, ideal for comparing outputs. Feature flags switch behavior per group without deployment.

**Strategies for data pipelines**

Shadow runs: the new pipeline version writes to a parallel table on the same inputs, a comparison job diffs outputs for some days, then consumers switch. Blue-green tables: build the new version fully, swap a view or table alias, keep the old for rollback. Canary by partition or segment: run new logic for one country or one day first. Time travel as safety net: restore a table to the version before the bad write (Delta RESTORE, Iceberg rollback to snapshot, BigQuery time travel and snapshots).

**Rollback or roll forward**

Rollback is preferred when quick and safe: stateless services, compatible schemas, no irreversible actions. Roll forward (a fix released quickly) when rollback would be worse: a migration already transformed data, messages in a new format are in a queue, external systems already received outputs. Expand and contract keeps rollback possible, which is a main reason to use it.

**Data written by the bad version**

Find the affected range from run logs (which version wrote which partitions), restore from table history or rebuild with the good version, then rebuild downstream in dependency order, validate with reconciliation, and inform consumers. Exports already sent to partners need a correction process. Idempotent, partition-based pipelines make this routine.

**Automated rollback**

Define health criteria: job success, duration within range, data tests passing, error rates. If the first run after deployment fails these, the orchestrator or deployment tool reverts to the previous artifact automatically and alerts. Practice rollbacks regularly: an untested rollback fails when needed.

**Database migrations and rollback**

Down migrations are often lossy or untested. Many teams write only forward migrations that are backward compatible with the previous code version, so code can roll back while the schema stays. Destructive steps come last, in a separate release, after a waiting period.

**Freeze windows and risk**

Code freezes before peaks (Black Friday, year-end close) reduce change risk but create large batches afterwards. Better: keep deploying small, safe changes with strong rollback, and freeze only high-risk changes.

**Communication**

Rollbacks affecting data visible to users need the same communication as incidents: what was wrong, from when, what is corrected.

**Canary analysis**

```python
from statistics import mean

baseline = [0.010, 0.012, 0.011, 0.009]
canary = [0.011, 0.010, 0.013, 0.012]
ratio = mean(canary) / mean(baseline)
print(round(ratio, 2), "promote" if ratio < 1.2 else "rollback")
```

**Output:** 1.1 promote. Error rate within 20 percent of the baseline.

**Restore a table version after a bad write (simulated time travel)**

```sql
CREATE TABLE sales_history AS SELECT * FROM (VALUES (1, 'PT', 100), (1, 'ES', 80), (2, 'PT', 100), (2, 'ES', 80), (3, 'PT', 0), (3, 'ES', 0)) AS t(version, country, revenue);
CREATE TABLE sales AS SELECT country, revenue FROM sales_history WHERE version = (SELECT MAX(version) FROM sales_history WHERE version < 3);
SELECT SUM(revenue) FROM sales;
```

**Result:** 180. Version 3 was written by the bad release, so the table is restored from version 2, like Delta RESTORE or an Iceberg rollback.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Traffic shifting | CodeDeploy, Lambda aliases | Cloud Run traffic splitting, Cloud Deploy canary |
| Table restore | Redshift snapshots, Iceberg rollback | BigQuery time travel |

## Examples

**Python: canary decision**

```python
baseline_error, canary_error = 0.010, 0.031
steps = [5, 25, 50, 100]
print("rollback" if canary_error > 2 * baseline_error else f"continue to {steps[1]} percent")
```

**Output:** rollback

**SQL: blue-green tables with a view switch**

```sql
CREATE TABLE sales_blue AS SELECT 'PT' AS country, 100 AS revenue;
CREATE TABLE sales_green AS SELECT 'PT' AS country, 105 AS revenue;
CREATE VIEW sales AS SELECT * FROM sales_green;
CREATE OR REPLACE VIEW sales AS SELECT * FROM sales_blue;
SELECT revenue FROM sales;
```

**Result:** 100. Switching the view back to blue is an instant rollback for readers.

**Python: rollback is not enough for data**

```python
written = {"2026-12-03": "bad", "2026-12-04": "bad", "2026-12-02": "good"}
print(sorted(d for d, state in written.items() if state == "bad"))
```

**Output:** ['2026-12-03', '2026-12-04']. After rolling back code, these partitions must be rebuilt.

## Common Pitfalls

- No tested rollback plan
- Destructive schema changes in the same release as code
- Canaries without metrics to judge them
- Forgetting the data written by the bad version

## Interview Questions

**1. Blue-green or canary?**

Blue-green switches all at once with fast rollback. Canary exposes a small share first to detect problems.

**2. When do you roll forward?**

When rollback is unsafe, for example after irreversible data or schema changes.

**3. How do you recover from a bad pipeline release?**

Roll back code, find affected partitions, restore or rebuild them, verify, and inform consumers.

## Interview Answers in Depth

**A pipeline release wrote wrong values for two days. How do you recover?**

**Strong answer:** Roll back or fix the code, identify affected partitions from run logs, restore from table history or rebuild with the good version, rebuild downstream in order, reconcile, inform consumers and correct exports, then add a test that would have caught it.

**Follow-up: what prevents it next time?** Shadow runs or data diffs before switching, and automatic verification after deployment.

**How would you release a major rewrite of a critical pipeline?**

**Strong answer:** Shadow run in parallel writing to new tables, daily automated comparison until differences are explained, switch consumers by view, keep the old pipeline for quick rollback, then retire it.

**Trap:** a big-bang switch on a Friday with no comparison.

**When can you not roll back?**

**Strong answer:** After irreversible schema or data changes, or when outputs left the system. Then roll forward, which is why destructive changes go last.

## Links

- Continuous Delivery and Deployment
- Backfills
