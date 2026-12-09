# Gathering Requirements

## Summary

Requirements decide the design. Separate **functional requirements** (what data, for whom, which outputs) from **non-functional requirements** (freshness, volume, availability, consistency, security, cost). Turn vague words like "real time" into numbers.

## Key Concepts

| Area | Questions to ask |
|---|---|
| Consumers | Who uses the data: dashboards, analysts, ML, applications, partners |
| Sources | Databases, events, APIs, files, how many, who owns them |
| Volume | Rows or events per day, size, growth per year, peaks |
| Freshness | Seconds, minutes, hours, daily: what is the real need |
| Correctness | Exactly once, deduplication, late data, corrections |
| History | Keep changes (SCD), retention period, reprocessing needs |
| Query patterns | Aggregates, point lookups, ad hoc, concurrency |
| Availability | Impact of downtime, recovery time and data loss tolerance |
| Security | PII, regulations, regions, access rules |
| Budget and team | Cost limits, team skills, existing tools |

**Making requirements measurable**

- "Real time" becomes "dashboard updated within 60 seconds for 99 percent of events"
- "Reliable" becomes "daily tables ready by 07:00 on 99.5 percent of days"
- "Big" becomes "200 GB a day, growing 50 percent a year"

## Deep Dive

**Why requirements matter most**

Most failed data projects did not fail on technology: they built the wrong thing, at the wrong freshness, with numbers nobody trusted. In interviews, requirement gathering is the first signal of seniority, because juniors jump to tools while seniors ask what decision the data supports. Every later choice should trace back to a requirement.

**Functional requirements**

What datasets and metrics are needed, at which grain, with which dimensions, for which consumers and tools. Which history: current state only, full change history, or snapshots. Which outputs: dashboards, ad hoc SQL, extracts to partners, APIs for applications, features for ML. Write them as "Finance can see daily revenue by country and product with returns subtracted".

**Non-functional requirements**

Freshness (latency from event to availability), completeness and correctness (duplicates, late data, reconciliation with source systems), availability and recovery (RPO and RTO), scale and growth, query performance and concurrency, retention, security and privacy, compliance (GDPR, data residency, audit), cost limits, and maintainability by the existing team.

**Digging behind words**

"Real time": what happens if it is five minutes old? Fraud blocking needs seconds; a marketing dashboard viewed twice a day does not. "Accurate": does it need to match the finance system to the cent, and on which day? "All data": every field, or the ones used? "Fast queries": for whom, how many concurrent users, on what size? Each answer can remove a large amount of complexity.

**Sources and their realities**

Ask who owns each source, whether it can be read with CDC or only through APIs, rate limits, how it signals deletes, how often schemas change, and whether there is a contract. Many design problems come from sources: an API that only returns current state, files that arrive late or twice, timestamps without time zones.

**Constraints**

Existing cloud and tools, team size and skills, budget, deadlines, and organizational boundaries (central team or domain teams). A design with Kafka, Flink and Kubernetes for a team of two SQL analysts is a wrong answer even if technically elegant.

**Prioritization**

Separate must-haves from nice-to-haves and phase the design: phase one delivers the core daily reporting, phase two adds near-real-time metrics. Interviewers like seeing an incremental path, because real platforms are built that way.

**Writing it down**

A short requirements list on the whiteboard, with numbers, turns into acceptance criteria and service level objectives. Later, when the interviewer challenges a choice, point to the requirement it serves. If a constraint changes, update the list and show which parts of the design change.

**From requirements to SLOs and checks**

```python
requirements = [("freshness", "orders visible within 15 min", "max(now - loaded_at) < 15 min"), ("completeness", "orders match source daily", "abs(source_count - target_count) = 0"), ("retention", "raw kept 2 years", "lifecycle rule 730 days")]
for kind, text, check in requirements:
    print(f"{kind}: {check}")
```

**Output:** freshness: max(now - loaded_at) < 15 min / completeness: abs(source_count - target_count) = 0 / retention: lifecycle rule 730 days. Each requirement becomes something you can monitor.

**Cost of tighter freshness**

```python
runs_per_day = {"daily": 1, "hourly": 24, "every 5 min": 288}
fixed_overhead_min = 2
for name, runs in runs_per_day.items():
    print(name, runs * fixed_overhead_min, "minutes of overhead per day")
```

**Output:** daily 2 / hourly 48 / every 5 min 576 minutes of overhead per day. Startup and scheduling overhead multiply with frequency, so freshness should be as tight as needed, not as tight as possible.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Data residency | Choose regions, AWS Organizations policies | Choose regions, organization policy on resource locations |
| Recovery objectives | Cross-region replication, backups | Dual and multi-region storage, backups |

## Examples

**Python: turn answers into SLOs**

```python
answers = {"freshness_min": 60, "ready_by": "07:00", "max_late_days": 3, "pii": True}
slos = [f"95 percent of events visible within {answers['freshness_min']} minutes", f"daily marts ready by {answers['ready_by']}", f"accept corrections up to {answers['max_late_days']} days late"]
if answers["pii"]:
    slos.append("PII masked outside the restricted zone")
print(len(slos), slos[-1])
```

**Output:** 4 PII masked outside the restricted zone

**Python: freshness drives the architecture**

```python
def style(freshness_seconds):
    if freshness_seconds < 60:
        return "streaming"
    if freshness_seconds < 3600:
        return "micro-batch"
    return "batch"

print([style(s) for s in (5, 900, 86400)])
```

**Output:** ['streaming', 'micro-batch', 'batch']. Rough thresholds: the cheapest style that meets the need wins.

## Common Pitfalls

- Accepting "real time" without asking what decision depends on it
- Ignoring late and corrected data
- Forgetting non-technical consumers and their tools
- Missing compliance requirements until the end

## Interview Questions

**1. Which questions do you ask first?**

Who consumes the data and for what, which sources, volume, freshness, correctness and history needs.

**2. How do you handle "we need real time"?**

Ask what action depends on it and what delay is acceptable, then choose the cheapest approach that meets it.

**3. Why ask about the team and budget?**

A design the team cannot operate or the company cannot afford is a bad design.

## Interview Answers in Depth

**The interviewer says: build a real-time dashboard for sales. What do you ask?**

**Strong answer:** Who looks at it and what action they take, how fresh it must be in minutes, which sources and volumes, whether numbers must match finance and when, how late and corrected orders work, which dimensions and history are needed, expected users, and existing tools and budget. Then I confirm assumptions in numbers before designing.

**Follow-up: they answer "as fast as possible".** I propose a target, for example under one minute for 99 percent of orders, and the cost difference versus five minutes.

**What non-functional requirements matter for data platforms?**

**Strong answer:** Freshness, correctness and completeness, availability and recovery, scalability, performance, security and compliance, cost and maintainability.

**Why ask about team skills?**

**Strong answer:** The team must operate the system. A simpler design they understand beats a sophisticated one they cannot run.

**Trap:** taking "real time" literally without asking what it is for.

## Links

- Capacity and Cost Estimation
- Source Systems and Data Contracts
