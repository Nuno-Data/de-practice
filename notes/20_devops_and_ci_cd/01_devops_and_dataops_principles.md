# DevOps and DataOps Principles

## Summary

DevOps joins development and operations to **deliver changes quickly and safely through automation, small changes and fast feedback**. DataOps applies the same ideas to data pipelines, adding data quality and data versioning.

## Key Concepts

| Principle | In practice |
|---|---|
| Version control everything | Code, SQL, infrastructure, configuration |
| Small, frequent changes | Short-lived branches, small pull requests |
| Automation | Build, test and deploy by pipelines |
| Fast feedback | Tests and checks within minutes |
| Shared ownership | Teams build and run what they ship |
| Measure | Delivery and reliability metrics |

**DORA metrics**

- Deployment frequency and lead time for changes measure speed
- Change failure rate and failed deployment recovery time measure stability
- High performers are good at both, not one at the cost of the other

## Deep Dive

**The problem DevOps solved**

Developers were rewarded for change, operations for stability, so each blamed the other. Releases were rare, huge and risky, which made them even rarer. DevOps breaks this loop: the same team builds and runs the software, changes are small and frequent, and automation makes each release boring. The key insight is counterintuitive: releasing more often makes systems more stable, because each change is small, understood and easy to undo.

**The three ways**

A useful frame from The Phoenix Project and The DevOps Handbook. Flow: make work move fast from idea to production, with small batches and no handoff queues. Feedback: detect problems quickly with tests, monitoring and reviews, close to where they are created. Continuous learning: blameless reviews, experiments, and time to improve the system. Naming this frame shows you know the background, not only the tools.

**DORA metrics in detail**

From the DevOps Research and Assessment program. Deployment frequency: how often you deploy to production. Lead time for changes: from commit to running in production. Change failure rate: share of deployments that cause a failure needing remediation. Failed deployment recovery time: how long to restore after such a failure (earlier called mean time to restore). The research found that speed and stability go together: elite teams deploy many times a day with low failure rates. Later reports added reliability as a fifth measure and studied rework rate. Measure them per team as trends, never as targets for individuals, or people game them.

**What DataOps adds**

Data pipelines have two inputs that change: code and data. A pipeline can break with no code change because the source changed. So DataOps adds data tests and monitoring in the delivery pipeline, environments with representative data, data versioning or table history for reproducibility, and orchestration with observability. It also treats analytics as a product with users and service levels. The DataOps Manifesto lists principles such as continual delivery of insight, reproducibility, and monitoring of quality and performance.

**Everything as code**

Pipelines, SQL models, orchestration DAGs, infrastructure, permissions, data quality rules, dashboards where possible, and documentation. Code can be reviewed, versioned, tested, and recreated. A pipeline configured by hand in a web UI is a single point of knowledge, cannot be reviewed, and cannot be rebuilt after a disaster. Interviewers ask this as "how would you rebuild the platform in another region".

**Platform thinking**

Mature organizations build an internal platform: templates for new pipelines, shared CI workflows, golden paths for deployment, self-service environments. Teams then deliver faster without each solving the same problems. The platform team treats other engineers as customers.

**Culture and practices**

Small pull requests reviewed within hours, trunk-based development, pairing on difficult changes, on-call shared by the team that builds, blameless incident reviews, and time reserved for reducing toil. Tools without these habits give automated chaos.

**Value stream mapping**

Draw the steps from idea to production with waiting times. Often coding is two days and waiting for review, test environment and approval is two weeks. Remove the waits first: that is where lead time goes.

**Where lead time goes**

```python
steps = {"code": 16, "wait_review": 30, "review": 2, "wait_test_env": 48, "test": 4, "wait_approval": 72, "deploy": 1}
waiting = sum(v for k, v in steps.items() if k.startswith("wait"))
print(sum(steps.values()), waiting, round(waiting / sum(steps.values()) * 100))
```

**Output:** 173 150 87. Hours in total and in waiting: 87 percent of lead time is waiting, not work.

**Speed and stability together**

```sql
CREATE TABLE teams AS SELECT * FROM (VALUES ('A', 60, 0.05), ('B', 4, 0.30), ('C', 20, 0.10)) AS t(team, deploys_month, failure_rate);
SELECT team, deploys_month, failure_rate, CAST(deploys_month * failure_rate AS DECIMAL(5,1)) AS failures FROM teams ORDER BY deploys_month DESC;
```

**Result:** team A deploys 60 times with 5 percent failures, team B 4 times with 30 percent. Illustrative numbers in the pattern the research describes: frequent small changes fail less often each.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| CI-CD service | CodePipeline, CodeBuild | Cloud Build, Cloud Deploy |
| Infrastructure as code | CloudFormation, CDK | Infrastructure Manager (Terraform) |
| Monitoring | CloudWatch | Cloud Monitoring |

## Examples

**Python: DORA metrics from deployment records**

```python
deploys = [("2026-12-01", False, 0), ("2026-12-01", True, 45), ("2026-12-02", False, 0), ("2026-12-03", False, 0), ("2026-12-04", True, 15)]
days = len({d for d, _, _ in deploys})
failures = [m for _, failed, m in deploys if failed]
print(round(len(deploys) / days, 2), round(len(failures) / len(deploys) * 100), sum(failures) / len(failures))
```

**Output:** 1.25 deploys per day, 40 percent change failure rate, 30.0 minutes to recover

**SQL: lead time from commit to production**

```sql
CREATE TABLE changes AS SELECT * FROM (VALUES ('c1', TIMESTAMP '2026-12-01 09:00', TIMESTAMP '2026-12-01 15:00'), ('c2', TIMESTAMP '2026-12-02 10:00', TIMESTAMP '2026-12-04 10:00')) AS t(id, committed, deployed);
SELECT MEDIAN(date_diff('hour', committed, deployed)) AS median_hours FROM changes;
```

**Result:** 27 hours, the median of 6 and 48

**Python: batch size and risk**

```python
changes_per_release = [1, 5, 20]
print([round(1 - 0.98 ** n, 2) for n in changes_per_release])
```

**Output:** [0.02, 0.1, 0.33]. With an illustrative 2 percent risk per change, big releases fail more often.

## Common Pitfalls

- Calling a team "DevOps" without changing how work flows
- Manual steps hidden in an automated process
- Measuring speed without stability
- Treating data pipelines as exempt from engineering practice

## Interview Questions

**1. What is DataOps?**

DevOps practices applied to data: version control, automated tests including data tests, CI-CD, monitoring and fast recovery.

**2. What are the DORA metrics?**

Deployment frequency, lead time for changes, change failure rate and failed deployment recovery time.

**3. Why small changes?**

They are easier to review, test and roll back, and fail less often.

## Interview Answers in Depth

**What does DevOps mean to you as a data engineer?**

**Strong answer:** Pipelines, models and infrastructure in version control, every change tested and deployed automatically in small steps, data quality checks in the pipeline, monitoring with alerts, and the team that builds a pipeline also running it and learning from incidents. Measured with DORA metrics and data incidents.

**Follow-up: how is DataOps different?** Data changes independently of code, so data tests, observability and reproducible environments are added.

**How would you improve a team that releases monthly with many failures?**

**Strong answer:** Map the value stream to find waits, automate tests and deployment, cut releases into small changes, add monitoring and rollback, and track DORA metrics to show progress.

**Trap:** proposing more approval steps, which makes batches larger and failures worse.

**Which metric would you pick if only one?**

**Strong answer:** Lead time for changes, because shortening it forces automation and small batches, but I would watch change failure rate next to it.

## Links

- Continuous Integration
- Why Data Quality Matters
