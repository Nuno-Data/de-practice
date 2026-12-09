# Choosing Storage and Compute

## Summary

Match storage and compute to **access patterns**: analytical scans want columnar warehouses or lakehouses, point lookups want key-value or relational databases, search wants search engines, and streams want logs like Kafka. Compute follows: SQL engines for most transformations, Spark or Flink for large or complex processing.

## Key Concepts

| Need | Good fit | Why |
|---|---|---|
| Analytics over large data | BigQuery, Snowflake, Redshift, Databricks SQL | Columnar, MPP, separate storage and compute |
| Open, multi-engine data | Lakehouse with Iceberg or Delta | Open formats, many engines, cheap storage |
| Transactions, app data | PostgreSQL, MySQL, Aurora, Cloud SQL, AlloyDB | ACID, indexes, joins |
| Key lookups at scale | DynamoDB, Bigtable, Cassandra | Predictable latency at huge scale |
| Event log and fan-out | Kafka, Kinesis, Pub/Sub | Ordered, replayable streams |
| Full-text search | OpenSearch, Elasticsearch | Inverted indexes |
| Fast dashboards | ClickHouse, Druid, Pinot | Low-latency aggregation |

**Compute choices**

- SQL in the warehouse (dbt) for most batch transformations
- Spark for very large joins, complex Python logic, ML features
- Flink or Spark Structured Streaming for stateful streaming
- Serverless functions for small event-driven tasks

**Decision factors**

- Latency, concurrency, data size, update pattern, team skills, cost model, lock-in

## Deep Dive

**Start from access patterns**

For each consumer, ask how data is read: full scans and aggregations over many rows (analytics), single records by key (application lookups), recent records in order (streams), text search, or graph traversal. And how it is written: append only, updates by key, deletes for privacy. Storage engines are optimized for specific combinations; mismatches cause most performance and cost problems.

**Analytical stores**

Columnar, compressed, massively parallel. Cloud warehouses (BigQuery, Snowflake, Redshift, Databricks SQL, Fabric) give SQL, security and concurrency features with little operation. Lakehouses with Iceberg or Delta keep data in open formats on object storage, readable by many engines (Spark, Trino, warehouses, DuckDB), at the price of more components to manage. Real-time OLAP stores (ClickHouse, Druid, Pinot) serve sub-second aggregations on fresh data for user-facing analytics. Most companies combine: a lakehouse for raw and large data, a warehouse or lakehouse SQL engine for modeling, and an OLAP store only where low latency is user-facing.

**Operational stores**

Relational databases for transactional workloads and moderate analytical queries; with read replicas for reporting at small scale. Key-value and wide-column stores (DynamoDB, Bigtable, Cassandra) for very high throughput lookups by key with predictable latency, designed around access patterns because joins and ad hoc queries are limited. Document stores for flexible nested records. Search engines for text and log exploration. Caches (Redis) for hot results.

**Streams as storage**

Kafka and similar logs store ordered events for a retention period, letting many consumers read independently and replay. Tiered storage extends retention cheaply. A log is not a query engine; consumers build their own views.

**Compute engines**

SQL in the warehouse handles most transformations: simple, scalable, and well understood by analysts. Spark handles very large data, complex transformations, Python and ML workloads, and lakehouse maintenance. Flink is the strongest for stateful, low-latency streaming with event time; Spark Structured Streaming covers many cases with micro-batches; managed Beam (Dataflow) unifies batch and streaming. Single-node engines (DuckDB, Polars) are surprisingly capable up to hundreds of GB and are cheap for many jobs. Serverless functions fit small, event-driven steps but not long or heavy processing.

**Cost models matter**

On-demand per byte scanned rewards pruning; per-second compute rewards auto-suspend and right-sizing; reserved capacity rewards steady workloads. Choose engines whose cost model fits the workload: spiky ad hoc queries suit on-demand, constant heavy pipelines suit reservations.

**Lock-in and portability**

Open formats and standard SQL reduce lock-in. Managed proprietary services reduce operations. The pragmatic answer: open formats for the core data that must outlive tools, managed services where they save effort, and avoid deep dependence on niche features without reason.

**Team and ecosystem**

A team strong in SQL and dbt will be productive with a warehouse; a team of software engineers might prefer Spark or Flink. Integration with existing identity, BI and governance tools often decides between otherwise equal options.

**Row versus column layout for an aggregate**

```sql
CREATE TABLE orders AS SELECT i AS order_id, i % 1000 AS customer_id, (i % 97) * 1.5 AS amount, repeat('x', 200) AS payload FROM range(100000) t(i);
SELECT COUNT(DISTINCT customer_id) AS customers, round(SUM(amount), 1) AS total FROM orders;
```

**Result:** 1000 customers and 7199527.5 in total. A columnar engine reads only customer_id and amount, never the 200-byte payload column.

**Choosing with a scoring function**

```python
def recommend(latency_ms, lookups_by_key, scan_heavy, needs_open_format):
    if lookups_by_key and latency_ms < 20:
        return "key-value store"
    if scan_heavy and latency_ms < 1000:
        return "real-time OLAP store"
    if scan_heavy:
        return "lakehouse" if needs_open_format else "cloud warehouse"
    return "relational database"

print(recommend(5, True, False, False), "|", recommend(500, False, True, False), "|", recommend(5000, False, True, True))
```

**Output:** key-value store | real-time OLAP store | lakehouse. A simplified rule, but it mirrors the questions to ask.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| Lakehouse | S3 with Iceberg, Athena, EMR | Cloud Storage with BigLake and Iceberg |
| Key-value | DynamoDB | Bigtable, Firestore |
| Relational | Aurora, RDS | AlloyDB, Cloud SQL, Spanner |

## Examples

**Python: choose by access pattern**

```python
def pick(pattern):
    table = {"scan_aggregate": "columnar warehouse or lakehouse", "point_lookup": "key-value store", "transactions": "relational database", "replay_stream": "event log", "text_search": "search engine"}
    return table[pattern]

print(pick("point_lookup"), "|", pick("scan_aggregate"))
```

**Output:** key-value store | columnar warehouse or lakehouse

**SQL: columnar scans read only needed columns**

```sql
CREATE TABLE widths AS SELECT * FROM (VALUES ('order_id', 8), ('customer_id', 8), ('amount', 8), ('status', 10), ('payload_json', 2000)) AS t(col, bytes);
SELECT SUM(bytes) AS row_store_bytes, SUM(bytes) FILTER (WHERE col IN ('customer_id', 'amount')) AS column_store_bytes FROM widths;
```

**Result:** 2034 and 16 bytes per row for SUM(amount) GROUP BY customer_id. The columnar engine skips the wide payload.

## Common Pitfalls

- Running analytics on the production OLTP database
- Using a key-value store for ad hoc analytical queries
- Picking Spark for jobs that a SQL warehouse does cheaply
- Choosing by fashion instead of access pattern

## Interview Questions

**1. Warehouse or lakehouse?**

Warehouse for simplicity and SQL-first teams, lakehouse for open formats, many engines, ML and very large raw data. Many companies combine both.

**2. When would you add a key-value store?**

For low-latency lookups by key from applications, such as serving features or profiles.

**3. Spark or SQL in the warehouse?**

SQL for most transformations, Spark for very large or complex processing and Python-heavy logic.

## Interview Answers in Depth

**Product wants to show each user their own usage statistics in the app. Where do you serve them from?**

**Strong answer:** Not from the warehouse directly, which is built for analysts, not thousands of concurrent low-latency requests. Precompute per-user aggregates in batch or streaming and serve them from a key-value store or a real-time OLAP engine with an API, keeping the warehouse as the source of truth.

**Follow-up: how fresh?** If minutes are fine, micro-batch updates; if seconds, a streaming job updating the serving store.

**Why not run everything on Spark?**

**Strong answer:** Warehouse SQL is simpler and often cheaper for most transformations; Spark adds value for very large or complex processing.

**How do you avoid vendor lock-in?**

**Strong answer:** Open table formats, standard SQL and dbt, infrastructure as code, and abstractions only where switching is realistic.

**Trap:** choosing a NoSQL database for analytics because it scales.

## Links

- Lake vs Warehouse vs Lakehouse
- Choosing a Database
