# What Data Engineers Do

## Summary

Data engineers build and run the systems that collect, store, transform and deliver data. Their job is to make data **reliable, timely, secure and easy to use** for analysts, data scientists, applications and the business.

## Key Concepts

**Core responsibilities**

- **Ingest:** bring in data from databases, APIs, files and events
- **Store:** choose and organize databases, warehouses and lakes
- **Transform:** clean, join and model raw data
- **Serve:** deliver data to dashboards, models and applications
- **Operate:** orchestrate, test, monitor, secure and control cost

**Related roles**

| Role | Main focus | Typical output |
|---|---|---|
| Data engineer | Data systems and pipelines | Reliable datasets and platforms |
| Analytics engineer | Transformation and modeling | Tested models and metrics |
| Data analyst | Answering business questions | Reports and dashboards |
| Data scientist | Statistics and prediction | Experiments and models |
| ML engineer | Running models in production | Model services and pipelines |

Boundaries vary by company. In a small team, one person may cover several roles.

**Core skills:** SQL, Python, data modeling, distributed processing, cloud, orchestration, software engineering and communication.

## Deep Dive

**The job in one sentence**

A data engineer makes data available, correct, timely, secure and affordable, so that other people can make decisions and build products with it. Tools come and go. Those five words do not. In an interview, if you can connect everything you did to one of them, you sound like an engineer instead of a tool user.

**Why the role exists**

Companies create data as a side effect of doing business. An order system is built to accept orders, not to explain why sales fell in March. Its data is spread over many applications, changes without notice, and uses different names for the same thing. Analysts and data scientists used to spend most of their time finding and cleaning data. Data engineering grew as a separate discipline because this work needs software engineering: version control, tests, automation, monitoring and design.

**What a real week looks like**

Some time goes to new pipelines and models. Much goes to understanding sources, talking with users, reviewing code, investigating why a number differs, fixing failures, reducing cost and changing existing pipelines. The glamorous part, designing a platform, is rare. The valuable part, making sure that yesterday's revenue is right, happens every day. Saying this honestly in an interview shows that you know the work.

**The invisible skills**

- Asking what decision the data will support
- Agreeing on definitions: what exactly is an active customer?
- Saying what will not be done, and why
- Explaining a delay or a wrong number without hiding it
- Writing things down so the next person does not need you

Many projects fail because the wrong thing was built correctly. Ten minutes of questions are often worth a week of code.

**How it differs from neighboring roles**

| Role | Main question | Main output |
|---|---|---|
| Data engineer | Can we trust and reach the data? | Pipelines, platforms, datasets |
| Analytics engineer | Does the data mean what people think? | Tested business models |
| Data analyst | What happened and why? | Analysis, dashboards |
| Data scientist | What will happen, what should we do? | Experiments, models |
| ML engineer | Can the model run reliably? | Model services |
| Software engineer | Does the product work for users? | Applications |
| Platform engineer | Can teams work safely by themselves? | Infrastructure, tools |

In a small company one person does several. The boundaries differ, so in an interview ask what the role covers: who models, who is on call, who owns the warehouse.

**Levels of seniority**

A junior engineer completes a well-defined pipeline with help. A mid-level engineer owns a pipeline from source to user, including its failures. A senior engineer chooses between designs, prevents problems for the whole team, and explains the trade-offs to non-engineers. The difference is not the number of tools. It is the size of the problem that you can be trusted with, and how unclear it may be at the start.

**Quality is not one thing**

Data can be complete but late, fresh but wrong, correct but unexplainable. For each dataset decide what matters most. A fraud system needs seconds and accepts some approximation. A legal report accepts a day and no approximation at all. Promising everything makes every pipeline expensive.

**Cost is part of the design**

A job that costs 40 euros per run and runs every hour costs about 350,000 euros per year. If the report is read once each morning, a daily run costs 14,600. Nobody made a mistake in code. Nobody asked how often the data is needed. An engineer who does this calculation before building is worth a lot.

**Responsibility for people's data**

Data engineers copy personal data from protected systems into places where many can read it. Collect what is needed, restrict access, mask, set retention, and make deletion possible. The question is not only whether we can move it, but whether we should.

**What AI changes**

Assistants write boilerplate, SQL and tests faster. They do not know your company's definition of revenue, which source lies, or what happens when the load is repeated. The part of the job that grows in value is specifying, verifying and owning. Data for AI systems also needs the same foundations: ownership, quality, permissions and lineage.

**Frequency is a cost decision**

```python
def yearly(cost_per_run, runs_per_day):
    return cost_per_run * runs_per_day * 365

print(yearly(40, 24), yearly(40, 1))
```

**Output:** 350400 14600

## AWS and GCP

| Responsibility | AWS | GCP |
|---|---|---|
| Ingest | DMS, Glue, Kinesis | Datastream, Pub/Sub, Dataflow |
| Store | S3, Redshift | Cloud Storage, BigQuery |
| Transform | Glue, EMR, Redshift | BigQuery, Dataflow, Managed Service for Apache Spark (formerly Dataproc) |
| Orchestrate | MWAA, Step Functions | Managed Service for Apache Airflow (formerly Cloud Composer), Workflows |
| Monitor | CloudWatch | Cloud Monitoring, Cloud Logging |

## Examples

**An online store wants a daily sales dashboard:**

1. Agree on what "sales" means, how fresh the data must be, and who uses it
1. Extract new and changed orders from the production database
1. Save the raw data in object storage
1. Remove duplicates, standardize currencies, and build fact and dimension tables
1. Test for missing orders and compare totals with the source
1. Schedule the pipeline and alert someone if it fails or runs late

A simple transformation from that pipeline:

```text
SELECT
    order_date,
    COUNT(*) AS orders,
    SUM(order_total) AS revenue
FROM clean_orders
WHERE status = 'completed'
GROUP BY order_date;
```

**SQL: check quality before publishing**

```sql
CREATE TABLE clean_orders (order_id INTEGER, order_date TEXT, status TEXT, order_total REAL);
INSERT INTO clean_orders VALUES
    (1, '2026-01-01', 'completed', 20.0),
    (2, '2026-01-01', 'completed', 30.0),
    (2, '2026-01-01', 'completed', 30.0),
    (3, '2026-01-02', 'cancelled', 15.0);

SELECT order_id, COUNT(*) AS copies
FROM clean_orders
GROUP BY order_id
HAVING COUNT(*) > 1;
```

**Result:** order 2 appears twice, so the load should stop or remove the duplicate.

**Python: a tiny extract, transform, load job**

```python
import csv, io, sqlite3

raw = io.StringIO("order_id,total\n1,20.00\n2,bad\n3,15.50\n")
good, rejected = [], []

for row in csv.DictReader(raw):
    try:
        good.append((int(row["order_id"]), float(row["total"])))
    except ValueError:
        rejected.append(row)

with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE orders (order_id INTEGER PRIMARY KEY, total REAL)")
    db.executemany("INSERT INTO orders VALUES (?, ?)", good)
    print(db.execute("SELECT COUNT(*), SUM(total) FROM orders").fetchone())
print(len(rejected), "rejected")
```

**Output:** (2, 35.5) and 1 rejected

## Common Pitfalls

- Choosing tools before understanding the requirement
- Building real-time pipelines when daily data is enough
- Treating a successful run as proof that the data is correct
- Leaving out ownership, documentation or monitoring
- Making pipelines that create duplicates when rerun
- Ignoring cost until the bill arrives

## Interview Questions

**1. What does a data engineer do?**

Builds and operates systems that turn raw data into reliable, usable data, from ingestion through serving.

**2. How is a data engineer different from a data analyst?**

The engineer makes trustworthy data available. The analyst uses it to answer business questions.

**3. How do you know a pipeline is successful?**

It meets its freshness and quality targets, recovers safely from failure, stays within budget, and serves a real need.

**4. What would you ask before building a pipeline?**

Who uses the data and why? What are the source, volume, freshness, quality, privacy and cost requirements?

**5. Tell me about a pipeline you built.**

Cover the problem, architecture, your decisions, one failure, and the measurable result. Add your own example here.

## Interview Answers in Depth

**What does a data engineer do?**

**Strong answer:** I make data usable for decisions and products. I bring it from operational systems, validate it, model it to match the business, and publish it with known freshness, quality and security. I also operate it: monitoring, recovery, cost and change. For example, in one project I would state the source, the users, the main failure I designed for, and the result for the business.

**Follow-up: how is that different from an analytics engineer?** The analytics engineer focuses on business models and definitions inside the warehouse. The data engineer also covers ingestion, platform, reliability and large-scale processing. The roles overlap.

**Trap:** answering with a list of tools.

**A stakeholder asks for real-time dashboards. What do you do?**

**Strong answer:** I ask what decision changes within minutes, who acts on it, and what a delay of one hour costs. I explain the price: more infrastructure, operation and complexity. I may propose a 15-minute batch first and measure use. If a person or system truly acts within seconds, I design streaming for that flow only.

**Tell me about a time you found wrong data in production.**

**Strong answer:** I structure it as situation, impact, investigation, fix and prevention. I say how many users were affected, how I told them, how I corrected history, and which check now prevents it. I use a true example and I say what I would do differently.

**Trap:** blaming the source team and stopping there.

## Links

- The Data Engineering Lifecycle
- ETL vs ELT
- Anatomy of a Data Pipeline
- Interview Process and Study Plan
