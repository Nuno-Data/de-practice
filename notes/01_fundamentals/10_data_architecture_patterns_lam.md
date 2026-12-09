# Data Architecture Patterns: Lambda, Kappa, Data Mesh

## Summary

Architecture patterns organize data systems around recurring needs. **Lambda** and **Kappa** address batch and stream processing. **Data mesh** addresses ownership across teams, so it is not a direct alternative to the other two.

## Key Concepts

| Pattern | Main idea | Strength | Trade-off |
|---|---|---|---|
| Lambda | Separate batch and speed paths | Fast results plus full recomputation | Duplicate logic |
| Kappa | One streaming path with replay | Simpler processing logic | Needs suitable history and replay |
| Data mesh | Domain-owned data products | Scales ownership | Needs organizational maturity |
| Data warehouse | Central modeled analytics | Consistency and governance | Can become a team bottleneck |
| Lakehouse | Table management on lake storage | Flexible workloads | Requires table maintenance |

**Data mesh principles**

- Domain ownership
- Data as a product
- Self-service data platform
- Federated computational governance

## Deep Dive

**Architecture is the set of decisions that are hard to change**

A pattern is a named answer to a recurring problem, together with its price. Never begin with the pattern. Begin with the forces: freshness, correctness, reprocessing, number of teams, skills and budget. The same pattern is excellent in one company and a disaster in another.

**Lambda: two paths, one truth later**

A batch layer calculates complete, accurate results from all history. A speed layer calculates quick, approximate results for recent data. A serving layer combines them. It was created when stream processors could not guarantee correct results. Its price is two implementations of the same logic in different systems. They drift apart, and then nobody knows which is right. It is still reasonable when fast and final numbers are truly different products, such as provisional and closed revenue.

**Kappa: one path, replay when needed**

Everything is a stream. To correct logic, you start a second version that reads the log from the beginning, let it catch up, and switch consumers. It removes the duplicate code. It requires long retention or a replayable archive, deterministic processing, enough capacity to catch up and a target that supports switching. Replaying two years of history at 20 times normal speed takes over a month, so calculate before promising.

**Medallion: quality as layers**

Bronze keeps what arrived, silver cleans and conforms, gold serves the business. The names matter less than the contracts: what is guaranteed at each layer, and who may read it. Common errors are copying data through three layers without adding anything, letting users build on bronze, and putting business rules in all three.

**Warehouse, lake, lakehouse**

A warehouse manages storage and compute with strong SQL, governance and performance. A lake stores any file cheaply, and the discipline is yours. A lakehouse adds table formats, so files behave like tables with transactions, and several engines can share them. The border is blurring: warehouses read open tables and lake engines offer warehouse features. The useful questions are who can write, which catalog is the authority, where permissions are enforced and how easily you can leave.

**Data mesh: an answer to an organizational problem**

When one central team serves 40 domains, it becomes the bottleneck and does not understand the meaning of the data. Mesh proposes four principles: domains own their data, data is treated as a product, a self-service platform makes that possible, and governance is federated, with global rules that are automated. It is not a technology and not simply giving each team a schema. Without platform and governance it becomes silos with a modern name. With five engineers you do not need it.

**Data fabric, briefly**

Fabric emphasizes a technical layer of metadata, integration and automation across many systems. Mesh emphasizes ownership. They can coexist.

**Event-driven architecture**

Systems publish facts, and others react. Producers do not know the consumers, so it is easy to add one. It is also hard to see the whole process. You need schemas, ownership, tracing, and a decision on ordering and replay. An event says what happened. A command asks for something. Mixing the two creates hidden dependencies.

**Modern stack, honestly**

Managed ingestion, cloud warehouse, SQL transformation, orchestration, catalog and BI. It starts quickly, with little operation. It can end with ten vendors, unclear cost and duplicated metadata. Prefer few tools that your team masters.

**How to choose**

| Force | Points toward |
|---|---|
| Daily decisions, SQL team | Warehouse with ELT |
| Seconds, event sources | Streaming, Kappa style |
| Fast plus final numbers | Separate provisional and final results |
| Many engines, open files | Lakehouse |
| Many domains, central bottleneck | Mesh principles |
| Small team, unclear needs | The simplest managed option |

Most companies need a combination, and the combination should be explained in one page.

**Evolution beats prediction**

Design so that change is cheap: keep raw data, separate storage from compute, use open formats where it matters, write contracts at boundaries, and record decisions with reasons and alternatives. A short decision record, with context, options, decision and consequences, saves the next team months.

**Replay time**

```python
history_days, speedup = 730, 20
print(history_days / speedup, round(history_days / (speedup - 1), 1))
```

**Output:** 36.5 days to read the history, and 38.4 including the new events that arrive meanwhile

**Provisional and final, clearly labelled**

```sql
CREATE TABLE speed(day INT, total INT); CREATE TABLE final(day INT, total INT);
INSERT INTO speed VALUES (1, 98), (2, 51); INSERT INTO final VALUES (1, 100);
SELECT s.day, COALESCE(f.total, s.total) AS total, f.day IS NOT NULL AS is_final
FROM speed s LEFT JOIN final f USING (day) ORDER BY s.day;
```

**Result:** Day 1 has 100 and is final. Day 2 has 51 and is provisional.

## AWS and GCP

| Pattern | AWS | GCP |
|---|---|---|
| Lambda | S3 and Glue, plus Kinesis and Flink | Cloud Storage and Spark, plus Pub/Sub and Dataflow |
| Kappa | MSK or Kinesis with Flink | Pub/Sub or Kafka with Dataflow |
| Data mesh | Lake Formation, SageMaker Catalog | Knowledge Catalog (formerly Dataplex), BigQuery sharing |
| Lakehouse | S3, Iceberg, Glue, Athena | Cloud Storage, Lakehouse, BigQuery |

## Examples

- **Lambda:** a live fraud count plus a corrected nightly count
- **Kappa:** rebuild customer activity by replaying retained events
- **Data mesh:** the payments team owns a documented payments dataset on a shared platform

**How to choose:**

1. Define users, freshness and quality needs
1. Decide how history will be recomputed
1. Assess team skills and ownership
1. Choose the simplest pattern that meets the needs
1. Record the trade-offs

**SQL: combine Lambda batch and speed results**

```sql
CREATE TABLE batch_sales (sales_date TEXT, revenue REAL);
CREATE TABLE speed_sales (sales_date TEXT, revenue REAL);
INSERT INTO batch_sales VALUES ('2026-01-01', 100), ('2026-01-02', 120);
INSERT INTO speed_sales VALUES ('2026-01-02', 118), ('2026-01-03', 40);

SELECT sales_date, revenue, 'batch' AS source FROM batch_sales
UNION ALL
SELECT s.sales_date, s.revenue, 'speed'
FROM speed_sales AS s
WHERE NOT EXISTS (
    SELECT 1 FROM batch_sales AS b WHERE b.sales_date = s.sales_date
)
ORDER BY sales_date;
```

**Result:** corrected batch values win for January 1 and 2. January 3 comes from the speed path.

**Python: rebuild Kappa state by replay**

```python
events = [("deposit", 100), ("withdraw", 30), ("deposit", 10)]

def replay(events):
    balance = 0
    for kind, amount in events:
        balance += amount if kind == "deposit" else -amount
    return balance

print(replay(events))
```

**Output:** 80

**Python: check a data product contract**

```python
contract = {"payment_id": str, "amount": float}

def violations(row):
    return [name for name, kind in contract.items() if not isinstance(row.get(name), kind)]

print(violations({"payment_id": "p1", "amount": 20.0}))
print(violations({"payment_id": "p2", "amount": "20"}))
```

**Output:** [], then ['amount']

## Common Pitfalls

- Choosing a pattern because it is fashionable
- Maintaining different business rules in two Lambda paths
- Assuming message retention is enough for every replay
- Calling decentralized storage a data mesh
- Moving ownership to domains without giving them tools or support

## Interview Questions

**1. What is the difference between Lambda and Kappa?**

Lambda has batch and streaming paths. Kappa uses one streaming path and replays history.

**2. What problem does data mesh address?**

Bottlenecks and unclear ownership when a central team serves many domains.

**3. Can these patterns be combined?**

Yes. For example, a domain in a data mesh may use Kappa for its pipelines.

**4. When would you avoid data mesh?**

When the organization is small or domain teams cannot own data products.

## Interview Answers in Depth

**Lambda versus Kappa?**

**Strong answer:** Lambda keeps separate batch and speed paths, which gives accurate and quick results with duplicated logic. Kappa keeps one streaming path and corrects by replaying. I prefer one implementation where possible. I accept two if the fast and final results have different purposes, and I reconcile them. For Kappa I check retention, determinism, and replay time.

**Trap:** describing the diagrams without the cost of each.

**Would you recommend a data mesh?**

**Strong answer:** Only if the problem is organizational: many domains, a central bottleneck and enough engineers in the domains. I would begin with ownership and contracts for a few data products, a self-service platform and automated rules. For a small company, clear ownership in one team is enough.

**Follow-up: how do you know it works?** Shorter time to deliver, products with owners and met service levels, fewer incidents at boundaries, real reuse.

**Design a data platform for a company of 200 people.**

**Strong answer:** I ask about users, sources, volume, freshness, regulation, team and budget. Without special needs: managed ingestion into a raw zone, a warehouse or lakehouse, tested SQL models in layers, an orchestrator, access control, monitoring and BI. I add streaming only for a specific decision. I name what I left out, and the signal that would make me add it.

**How do you avoid vendor lock-in?**

**Strong answer:** I cannot avoid it fully. I decide where it matters: data in open formats with an exportable catalog, transformations in portable SQL where reasonable, and infrastructure as code. I accept lock-in where the managed value is larger than the exit cost, and I write that estimate down.

## Links

- Batch vs Streaming
- Lake vs Warehouse vs Lakehouse
- Trade-offs and Decision Records
