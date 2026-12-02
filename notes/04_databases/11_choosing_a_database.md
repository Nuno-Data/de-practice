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

## Links

- OLTP vs OLAP
- Choosing Storage and Compute
