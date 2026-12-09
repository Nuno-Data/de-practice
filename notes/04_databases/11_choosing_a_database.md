# Choosing a Database

## Summary

Choose a database from **queries, data, guarantees and operations**. A relational database is often a sensible starting point, while specialized databases should solve a clear need.

## Key Concepts

| Need | Start by considering |
|---|---|
| Transactions and relationships | PostgreSQL or MySQL |
| Large analytical scans | BigQuery, Redshift or Snowflake |
| Simple lookups at scale | DynamoDB or another key-value database |
| Flexible documents | MongoDB or Firestore |
| High-volume wide-column access | Cassandra or Bigtable |
| Complex relationships | Neo4j or Neptune |
| Text search | OpenSearch or Elasticsearch |
| Time series | TimescaleDB or InfluxDB |
| Vector search | pgvector or a vector database |

**Questions to ask**

1. What are the most important reads and writes?
1. What consistency and latency are required?
1. How large will data and traffic become?
1. What recovery, security and residency are needed?
1. Can the team operate and pay for it?

## Deep Dive

**The answer is a short list of questions**

Choosing well is not about knowing forty products. It is about asking what the data is, how it is read and written, what must never go wrong, how large it will be, who will operate it and what it costs. If you ask these aloud in an interview, you are already ahead of those who begin with a product name.

**Requirements as numbers**

- Reads and writes per second, average and peak
- Latency at the 99th percentile
- Size now and in three years
- Largest item and largest query
- Data loss and downtime allowed
- Regions and legal restrictions
- People who can operate it

Without numbers, every database is suitable. 200 writes per second is nothing special. 200,000 is.

**Access patterns first**

Write the ten most important reads and writes in words. One order by ID. The last 20 orders of a customer. Revenue by day for five years. Products similar to this text. These four suggest, in order, any key access, an ordered index, a column store and a vector or text search. They may live in one relational database at small scale, or in four systems at large scale.

**Start with a relational default**

PostgreSQL and similar systems give transactions, constraints, joins, JSON, full text, geography and vectors. They are known by many people, and there is managed service everywhere. The right question is what makes a relational database insufficient here. Acceptable answers: sustained write rates beyond one machine, very large analytical scans, predictable single-digit millisecond access at massive scale, variable-depth graphs, or multi-region writes.

**A decision table**

| Main need | Candidate |
|---|---|
| Transactions with rules | PostgreSQL, MySQL, Aurora, Cloud SQL |
| Global transactions | Spanner, distributed SQL |
| Key lookup at any scale | DynamoDB, Bigtable, Redis as cache |
| Flexible documents | MongoDB, Firestore, DocumentDB |
| Analytics | BigQuery, Redshift, Snowflake, Databricks |
| Local analytics | DuckDB |
| Search | OpenSearch, Elasticsearch |
| Relationships | Neo4j, Neptune |
| Time series | InfluxDB, TimescaleDB |
| Similar meaning | pgvector, dedicated vector stores |

Use this to begin a discussion, not to end it.

**Each additional database has a fixed cost**

Backups, upgrades, monitoring, access control, on-call knowledge, integration and consistency between copies. Two systems that hold the same fact will disagree one day. Add a second when the first clearly cannot meet a requirement, and name one as the source of truth.

**Think about what you cannot change**

Easy to change: indexes, instance size, caches. Hard: the data model, partition key, consistency model, provider, and the number of applications that connect directly. Spend the time on the second list.

**Test like a skeptic**

Use your own data shape, skew and size. Include concurrent writes, failure of a node, backup restore, schema change and the worst query. Measure p99 and cost, not only averages. A benchmark by the vendor answers the vendor's question.

**Cost models differ**

Servers cost by hour, also when idle. Serverless costs by request or bytes: nearly free when small, surprising when a job scans everything each minute. 1,000 requests per second are 2.6 billion per month, so a price per million matters. Include network, backups, replicas and people.

**Security and compliance**

Encryption, network isolation, fine-grained permissions, audit, data location, retention and deletion may exclude candidates immediately. Ask early.

**Writing the decision**

One page: context, requirements, options considered, decision, consequences, and the signal that would make us reconsider. In an interview, finishing with the signal is powerful: if writes exceed 20,000 per second or a tenant grows beyond one machine, I would move this table to X.

**Requests per month**

```python
per_month = 1000 * 86_400 * 30
price_per_million = 1.0
print(per_month, round(per_month / 1e6 * price_per_million))
```

**Output:** 2592000000 2592. At an illustrative 1 dollar per million requests, 1,000 per second cost 2,592 dollars per month.

**A weighted comparison, with a veto**

```python
weights = {"fit": 5, "operate": 3, "cost": 2}
options = {
    "PostgreSQL": {"fit": 4, "operate": 5, "cost": 4, "meets_rpo": True},
    "KV store": {"fit": 2, "operate": 4, "cost": 5, "meets_rpo": True},
    "New engine": {"fit": 5, "operate": 5, "cost": 5, "meets_rpo": False},
}
scores = {n: sum(weights[k] * o[k] for k in weights) for n, o in options.items() if o["meets_rpo"]}
print(scores, max(scores, key=scores.get))
```

**Output:** {'PostgreSQL': 43, 'KV store': 32} PostgreSQL. The engine with the best marks is excluded because it fails a must.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| General relational | RDS, Aurora | Cloud SQL, AlloyDB |
| Global relational | Aurora DSQL | Spanner |
| Key-value | DynamoDB | Bigtable, Firestore |
| Warehouse | Redshift | BigQuery |
| Cache | ElastiCache | Memorystore |
| Graph | Neptune | Spanner Graph |
| Search | OpenSearch Service | Elasticsearch partner service, BigQuery search |

## Examples

**Python: compare choices with weighted criteria**

```python
weights = {"transactions": 5, "flexible_queries": 4, "low_operations": 3}
scores = {
    "managed PostgreSQL": {"transactions": 5, "flexible_queries": 5, "low_operations": 4},
    "key-value": {"transactions": 3, "flexible_queries": 1, "low_operations": 5},
}
for name, values in scores.items():
    print(name, sum(weights[k] * values[k] for k in weights))
```

**Output:** managed PostgreSQL 57, then key-value 34. Scores support a discussion but do not replace testing.

**Python: estimate storage**

```python
rows_per_day, bytes_per_row, days, copies = 2_000_000, 500, 365, 2
total_gb = rows_per_day * bytes_per_row * days * copies / 1_000_000_000
print(total_gb)
```

**Output:** 730.0 GB before indexes, compression and other overhead

**SQL: prove the critical query on realistic data**

```sql
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, ordered_at TEXT, total REAL);
WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 1000)
INSERT INTO orders SELECT x, x % 50, '2026-01-01', x FROM n;
CREATE INDEX ix_orders_customer_date ON orders (customer_id, ordered_at);
EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 7 ORDER BY ordered_at DESC LIMIT 20;
```

**Result:** the query searches the index without a separate sort.

**Example decisions**

- **Online orders:** PostgreSQL for transactions and flexible queries
- **Company reporting:** BigQuery or Redshift for analytical scans
- **Shopping sessions:** a key-value database with expiration
- **Product search:** a search engine fed from the main database

## Common Pitfalls

- Choosing from popularity or maximum scale claims
- Adding several databases too early
- Benchmarking unrealistic queries
- Ignoring migration, backup and operating cost

## Interview Questions

**1. How do you choose a database?**

Define access patterns and guarantees, compare a short list, then test the critical workload.

**2. Why start with PostgreSQL?**

It covers many needs well, with strong transactions and flexible querying.

**3. When should you add another database?**

When a measured need justifies the extra consistency and operating work.

## Interview Answers in Depth

**Which database would you use for an e-commerce company?**

**Strong answer:** I ask about traffic, team and regions. A typical answer: a relational database for orders, payments and stock, because of transactions. A cache for sessions and hot products. A search engine for the catalog, fed by events. A warehouse for analytics through CDC. The relational database is the source of truth. At small scale I would start with it alone, plus a warehouse.

**Follow-up: what about a flash sale?** The hot stock row becomes the bottleneck, so I use atomic conditional updates, reservations with expiry, queues and perhaps split stock counters.

**Trap:** proposing five systems for a small shop.

**PostgreSQL or DynamoDB?**

**Strong answer:** PostgreSQL if I need joins, flexible queries, constraints and transactions over several entities. DynamoDB if access is by known keys, the scale or latency demands it, and the team accepts modeling by access pattern. I check item size, secondary indexes, transactions and cost for the real read and write mix.

**How do you migrate to another database without downtime?**

**Strong answer:** Schema and mapping first, then a snapshot plus CDC, dual reads or comparison in the background, gradual move of reads, a short pause or careful switch for writes, validation, and a way back by reverse replication for a time. I test with production volume.

## Links

- OLTP vs OLAP
- Choosing Storage and Compute
