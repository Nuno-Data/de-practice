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

## Links

- Batch vs Streaming
- Lake vs Warehouse vs Lakehouse
- Trade-offs and Decision Records
