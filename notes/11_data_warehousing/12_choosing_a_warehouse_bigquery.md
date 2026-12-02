# Choosing a Warehouse: BigQuery, Redshift, Snowflake, Synapse and Fabric

## Summary

Choose a warehouse by testing **workloads, data location, team skill, governance, operations and total cost**. There is no best platform for every case.

## Key Concepts

| Platform | Strong starting fit | Check |
|---|---|---|
| BigQuery | Google Cloud and serverless analytics | Scan and capacity cost |
| Redshift | AWS analytics and integrations | Layout and workload design |
| Snowflake | Cross-cloud managed warehouse | Credits and governance |
| Synapse dedicated SQL | Existing Synapse estates | Future platform and migration plans |
| Fabric Data Warehouse | Microsoft data and BI platform | Capacity and feature fit |
| Databricks SQL | Lakehouse workloads | Compute and platform fit |

- Include migration, skills, support and data movement in total cost
- Test realistic concurrency and failures

## AWS and GCP

| Question | AWS | GCP |
|---|---|---|
| Native warehouse | Redshift | BigQuery |
| Query lake files | Athena, Redshift Spectrum | BigQuery external and Lakehouse tables |
| Streaming | Kinesis, MSK, streaming ingestion | Pub/Sub, Dataflow, Storage Write API |
| Governance | Lake Formation, Glue | Knowledge Catalog, IAM |

## Examples

**Python: compare with weighted criteria**

```python
weights = {"skill": 5, "integration": 4, "low_operations": 3}
scores = {
    "warehouse A": {"skill": 5, "integration": 3, "low_operations": 4},
    "warehouse B": {"skill": 2, "integration": 5, "low_operations": 5},
}
for name, values in scores.items():
    print(name, sum(weights[key] * values[key] for key in weights))
```

**Output:** A scores 49 and B scores 45.

**Python: compare pricing assumptions**

```python
scans = [(100, 0.2), (20, 2)]
tebibytes = sum(queries * size for queries, size in scans)
on_demand, reserved = tebibytes * 6, 350
print(tebibytes, on_demand, "reserved" if reserved < on_demand else "on demand")
```

**Output:** 60.0 360.0 reserved with illustrative prices

**SQL: a repeatable benchmark query**

```sql
CREATE TABLE facts AS
SELECT range AS id, range % 100 AS customer_id, range % 10 AS city_id, range % 50 AS amount FROM range(100000);
SELECT city_id, COUNT(*) AS n, SUM(amount) AS total
FROM facts WHERE customer_id < 10
GROUP BY city_id ORDER BY city_id LIMIT 3;
```

**Result:** each of the first three cities has 1000 rows, with totals 0, 1000 and 2000.

**Evaluation plan**

1. Choose representative data and queries
1. Set security, freshness and concurrency requirements
1. Load, query, update and recover
1. Measure time, cost and effort
1. Record trade-offs and unknowns

## Common Pitfalls

- Choosing from a generic benchmark
- Comparing list price only
- Ignoring exit and migration cost
- Testing one query with one user

## Interview Questions

**1. How would you choose a warehouse?**

Define weighted needs and test representative workloads end to end.

**2. Why include concurrency?**

Many users can reveal queueing and cost that one query hides.

**3. What is total cost?**

Compute, storage, movement, licenses, migration, operations, support and failure.

## Links

- Choosing Storage and Compute
- Trade-offs and Decision Records
