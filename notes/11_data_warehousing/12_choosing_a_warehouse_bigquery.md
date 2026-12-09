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

## Deep Dive

**The decision is mostly already made**

Where is the data, what does the team know, which contracts and security approvals exist, which BI tool is used? In many companies these answer most of the question. Moving 500 TB between clouds costs money, time and risk, perhaps for a small gain in speed. Saying this shows experience. Feature comparison comes after constraints.

**Requirements before candidates**

Write numbers: data size and growth, loads per day, freshness, concurrent users at peak, p95 goal, regions and residency, recovery goals, security rules, languages besides SQL, budget, people available. Mark the few that can eliminate a candidate. Residency eliminates. "Good performance" does not.

**BigQuery in one paragraph**

Serverless, nothing to size at the start, strong at huge scans and at integration with Google services, streaming and SQL machine learning. Pay by scanned bytes or capacity editions. Risks: uncontrolled scans, little control over single-query resources, cost surprise without limits, dependence on Google Cloud.

**Redshift in one paragraph**

Deep AWS integration, provisioned or serverless, predictable cost with reservations, strong on tuned steady workloads, Spectrum for S3, zero-ETL from several databases. Risks: distribution and sort choices still matter in provisioned clusters, and vacuum and analyze are mostly automatic but must be understood.

**Snowflake in one paragraph**

Same experience on three clouds, simple workload isolation, cloning, sharing and a marketplace. Risks: credits grow with careless warehouses, features depend on edition, background services add cost, proprietary storage by default, although Iceberg tables exist.

**Microsoft in one paragraph**

Fabric is the strategic direction: one capacity, OneLake with Delta, warehouse, lakehouse and Power BI together. Synapse dedicated pools are in existing estates, and new projects should confirm Microsoft's current guidance. Risks: capacity shared by all workloads, so one notebook may slow reports, and features that are still maturing.

**Databricks SQL**

If the team already builds in Spark and Delta, SQL warehouses on the same tables avoid a second copy. If the team is pure SQL and BI, a classic warehouse may be simpler.

**A proof of concept that is worth something**

Two weeks, three candidates at most, your own data at real size, 20 queries from your history, the real load, 50 concurrent users, one failure and recovery, one permission audit, and the first month's bill estimated from the measured use. Fix the rules before seeing the results. Vendors' benchmarks measure their best case.

**Total cost over three years**

Compute, storage, network, ingestion tools, migration, training, operations and support, exit. A platform 20,000 cheaper per year that needs half an engineer more is dearer. Calculate it, as the example does.

**Keep the exit open**

Raw data in open files you own, transformations in mostly standard SQL with dbt, definitions in code, orchestration outside the warehouse, and few proprietary procedures. Total portability is an illusion and has a price, so choose which dependencies you accept.

**Migration is where projects fail**

Inventory, retire unused objects first (often a large share), migrate by business subject, run in parallel, reconcile totals automatically, switch consumers, then close the old system. SQL differences that bite: dates and time zones, null ordering, integer division, case sensitivity, MERGE behavior, decimal precision. A long parallel phase doubles cost, so set an end date.

**Write the decision**

Context, options, criteria, result, consequences, and the trigger for review. In two years someone will ask why.

**Three-year cost, including people**

```python
def three_years(platform, people_fte, migration, salary=70_000):
    return round(3 * (platform + people_fte * salary) + migration)

print(three_years(100_000, 1.5, 0), three_years(120_000, 1.0, 40_000))
```

**Output:** 615000 610000. The platform that looks more expensive is slightly cheaper overall, under these assumptions.

**Integer division changes between systems**

```sql
SELECT 1 / 2 AS duckdb_division, 1 // 2 AS integer_division, CAST(1 AS DECIMAL(10, 2)) / 2 AS explicit_division;
```

**Result:** 0.5, 0 and 0.5. Redshift and PostgreSQL return 0 for 1 / 2, while BigQuery and Snowflake return 0.5.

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

## Interview Answers in Depth

**Which warehouse would you choose for us?**

**Strong answer:** First I ask about data location, existing contracts, team skills, concurrency, freshness, residency and budget. I eliminate by hard constraints, test two or three with your own workload, and compare three-year cost including operations. If everything is on one cloud with a small team, I start from its native warehouse and require a reason to leave.

**Trap:** naming a favorite before asking anything.

**BigQuery or Snowflake?**

**Strong answer:** BigQuery if we live in Google Cloud and prefer no compute to manage. Snowflake if we need several clouds, strong isolation by warehouse, or sharing with partners. Cost depends on the pattern: short scans of few columns favor bytes, busy compute favors time. I would measure.

**How would you migrate from Redshift to another warehouse?**

**Strong answer:** Inventory and usage, remove the unused, convert SQL with tests for known differences, migrate by subject, run both and compare keys, counts and sums daily, move consumers, then decommission at a fixed date. Rollback is possible until the old system stops receiving loads.

## Links

- Choosing Storage and Compute
- Trade-offs and Decision Records
