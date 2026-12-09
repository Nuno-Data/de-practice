# Trade-offs and Decision Records

## Summary

Every design choice trades something: latency against cost, consistency against availability, flexibility against simplicity, build against buy. Strong engineers **name the trade-off, choose deliberately for the requirements, and record the decision** in an Architecture Decision Record (ADR).

## Key Concepts

| Trade-off | One side | Other side |
|---|---|---|
| Latency vs cost | Streaming, always-on | Batch, scheduled |
| Consistency vs availability | Strong consistency | Higher availability, eventual consistency |
| Normalized vs denormalized | Less duplication, easy updates | Faster reads, simpler queries |
| Managed vs self-hosted | Less operations, higher unit cost, lock-in | Control, lower unit cost, more people time |
| Build vs buy | Exact fit | Faster delivery, vendor dependence |
| Generic vs specialized | One platform for all | Best tool per job, more integration |
| Exactly once vs at least once | Complex, slower | Simpler, needs deduplication |

**ADR structure**

- Title and date
- Context: the problem and constraints
- Options considered with pros and cons
- Decision and the reasons
- Consequences: what becomes easier and harder, when to revisit

**Reversible and irreversible decisions**

- Decide reversible choices fast, invest time in hard-to-reverse ones (storage formats, cloud, data model)

## Deep Dive

**Why trade-offs are the heart of design interviews**

There is rarely a single correct architecture. Interviewers present constraints to see whether you recognize tensions and decide deliberately. Phrases like "it depends" are fine only when followed by "on these factors, and given our requirements I choose this". Naming the cost of your choice ("this adds about five minutes of latency, which our requirement allows") is the clearest signal of seniority.

**Latency versus cost and complexity**

Streaming keeps compute running, needs state management, and makes correctness harder. Batch is cheaper and simpler but slower. Micro-batch sits in the middle. Choose the slowest option that meets the requirement, and isolate fast paths to the few metrics that need them.

**Consistency versus availability**

In distributed systems, during network partitions you must choose between refusing requests (consistency) and serving possibly stale data (availability). For analytics, eventual consistency is usually acceptable if it is visible (freshness timestamps). For financial reconciliation, consistency across tables matters more, which favors atomic commits and publishing complete snapshots.

**Normalization versus denormalization**

Normalized models avoid duplication and simplify updates; denormalized wide tables make queries faster and simpler for consumers. Modern columnar engines make wide tables cheap to read. A common answer: normalized or dimensional core models, and wide marts for specific consumers.

**Managed versus self-hosted, build versus buy**

Managed services cost more per unit but save engineering time, which is usually the scarcest resource. Self-hosting can pay off at large, steady scale or for special requirements. Buying connectors or tools gets results quickly; building gives an exact fit and control. Evaluate total cost: licenses, cloud cost, engineering time to build and operate, and the risk of the vendor changing price or direction.

**Flexibility versus simplicity**

Generic frameworks and configuration-driven pipelines promise reuse but can become harder to understand than direct code. Add abstraction when the third similar case appears, not the first.

**Reversibility**

Some decisions are expensive to reverse: storage formats, primary cloud, core data model, identity scheme, partition keys of large tables. Spend time and write ADRs for those. Others (a library, a dashboard tool for one team) can be decided quickly and changed later.

**Architecture Decision Records**

An ADR is a short markdown file in the repository: context, options, decision, consequences, status. ADRs prevent repeating old discussions, help new team members understand why things are as they are, and make it visible when the context changes enough to revisit. Keep them short; a page is enough.

**Presenting trade-offs in interviews**

Use a pattern: option A gives X but costs Y; option B gives Z but costs W; given requirement R, I choose A, and I would revisit if R changes. Draw a small table if helpful. When the interviewer pushes back, consider the new information honestly; changing your mind for a good reason is a positive signal.

**Total cost of ownership: managed versus self-hosted**

```python
def yearly_cost(infra_usd_month, engineer_fte, fte_cost=120_000):
    return infra_usd_month * 12 + engineer_fte * fte_cost

managed = yearly_cost(9_000, 0.2)
self_hosted = yearly_cost(4_000, 1.0)
print(managed, self_hosted)
```

**Output:** 132000.0 168000.0. Illustrative numbers: the cheaper infrastructure costs more once operating time is counted.

**Sensitivity of a decision to its key assumption**

```python
for latency_needed_s in (5, 60, 300, 3600):
    choice = "streaming" if latency_needed_s < 60 else "micro-batch" if latency_needed_s <= 300 else "batch"
    print(latency_needed_s, choice)
```

**Output:** 5 streaming / 60 micro-batch / 300 micro-batch / 3600 batch. Showing where the decision flips is more convincing than a single answer.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Architecture guidance | AWS Well-Architected Framework | Google Cloud Architecture Framework |
| Reference architectures | AWS Architecture Center | Cloud Architecture Center |

## Examples

**Python: weighted decision matrix**

```python
weights = {"meets_latency": 0.35, "cost": 0.25, "team_skills": 0.2, "operations": 0.2}
options = {"managed streaming": {"meets_latency": 9, "cost": 5, "team_skills": 7, "operations": 9}, "self-hosted Kafka + Flink": {"meets_latency": 9, "cost": 7, "team_skills": 4, "operations": 3}, "micro-batch": {"meets_latency": 6, "cost": 9, "team_skills": 9, "operations": 8}}
scores = {o: round(sum(weights[k] * v for k, v in s.items()), 2) for o, s in options.items()}
print(scores)
```

**Output:** {'managed streaming': 7.6, 'self-hosted Kafka + Flink': 6.3, 'micro-batch': 7.75}. Close scores mean the decision depends on how strict the latency requirement really is.

**ADR example (not run here)**

```text
# ADR 007: Use micro-batch for order events
Date: 2026-12-04
Context: Dashboards need data within 15 minutes; team knows SQL and Airflow, not Flink.
Options: managed streaming, self-hosted Kafka + Flink, micro-batch every 5 minutes.
Decision: micro-batch with incremental dbt models every 5 minutes.
Consequences: cheaper and simpler; cannot go below about 5 minutes; revisit if fraud detection needs seconds.
```

## Common Pitfalls

- Presenting one option as if there were no alternatives
- Choosing the most impressive technology instead of the simplest that works
- Decisions lost in chat threads, re-discussed every quarter
- Ignoring operating cost in people time

## Interview Questions

**1. Tell me about a trade-off you made.**

Describe the context, options, the criteria you weighed, the decision, and what you would change now.

**2. Managed service or self-hosted?**

Managed by default for small teams; self-hosted when scale, cost or control justify the operations work.

**3. What is an ADR?**

A short document recording a decision, its context, options and consequences.

## Interview Answers in Depth

**Tell me about a technical decision you made and its trade-offs.**

**Strong answer:** Use a real example with context, for example choosing incremental dbt models every 15 minutes instead of a streaming job for operations dashboards. Explain the requirement (15 minutes was enough), the options, the criteria (cost, team skills, reliability), the decision, the result (cheaper, simpler, met SLOs), and what would make you revisit it.

**Follow-up: what went wrong?** Be honest, for example late-arriving updates needed a lookback window, and how you fixed it.

**When would you self-host Kafka instead of a managed service?**

**Strong answer:** At large, stable scale where managed pricing is much higher, with a team experienced in operating Kafka, or when special configuration is required. Otherwise managed.

**Trap:** claiming one technology is always best.

**What is an ADR and why use it?**

**Strong answer:** A short record of an important decision with context and consequences, so later teams know why and when to revisit.

## Links

- System Design Framework
- CAP Theorem and Consistency Models
