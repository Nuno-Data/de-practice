# Benchmarking and Load Testing

## Summary

A benchmark compares options **fairly**: same data, same queries, same conditions, several runs, warm and cold caches stated. A load test checks behaviour under **expected and peak load**, finds the breaking point and checks that latency and errors stay inside the SLO. Report percentiles and cost, not one number.

## Key Concepts

| Topic | Good practice |
|---|---|
| Workload | Real queries and realistic data volume and skew |
| Runs | Warm-up, then several measured runs; report median and spread |
| Caches | Say whether results are cold or warm; disable result caches when comparing engines |
| Metrics | Latency p50, p95, p99, throughput, errors, cost per run |
| Isolation | No other load on the system, or report it |
| Change one thing | Engine, size or setting, not all at once |

**Load test types**

- Load test: expected traffic for a period
- Stress test: increase until it breaks, find the limit
- Spike test: sudden peak, such as a campaign or month end
- Soak test: long duration, finds leaks and slow growth

**Tools**

- Standard benchmarks: TPC-H, TPC-DS (for comparisons, not marketing claims)
- Load generators: Locust, k6, JMeter, kafka-producer-perf-test

## Deep Dive

**What makes a benchmark fair**

A benchmark answers a specific question, such as "which warehouse runs our 30 most important queries at the lowest cost within our latency target?". It must use the same data, the same queries and comparable settings for every option. It should state cache state, cluster sizes, concurrency and the version of each system. Vendor benchmarks are tuned for the vendor; trust only tests on your own workload.

**Representative workload**

Use real queries from the query log, weighted by how often they run, and realistic data volume, distribution and skew. Toy datasets fit in memory and hide skew. Include the ugly queries and the concurrent load from dashboards at 09:00, not just a single user.

**Measurement discipline**

Warm up first, then run each case several times, and report the median and percentiles. Turn off result caches when comparing engines, or report warm and cold separately. Record cost per run with the actual pricing model. Change one variable at a time. Keep the scripts in version control so the benchmark can be repeated after an upgrade.

**Statistics without fooling yourself**

Small differences are often noise. Compare the spread of repeated runs with the difference between options. Look at the full latency distribution: two systems with the same median can have very different p99. For throughput tests, report sustained throughput, not the first minute.

**Load testing a data service**

For an API, a streaming pipeline or a dashboard backend, define expected and peak load from requirements: requests per second, events per second, concurrent users. Run a load test at the expected level for a while, a stress test that increases load until errors or latency break the SLO, a spike test for sudden peaks, and a soak test for hours to find memory leaks and growing lag. Watch the whole chain: producers, brokers, consumers, databases, and autoscaling reaction time.

**Kafka and streaming specifics**

Measure end-to-end latency (event time to availability), consumer lag under load and after a spike, recovery time after a consumer restart, and the effect of rebalancing. kafka-producer-perf-test and kafka-consumer-perf-test give baselines for the brokers; real tests need your message sizes and processing logic.

**Report results usefully**

A good report states the question, the setup, the results as percentiles and cost, the limits found, and a recommendation. It also says what was not tested.

**Throughput where latency breaks**

```python
service_ms = 50
workers = 8
capacity = workers * 1000 / service_ms
for load in (80, 140, 155):
    util = load / capacity
    print(load, round(util, 2), round(service_ms / (1 - util)))
```

**Output:** 80 0.5 100 / 140 0.88 400 / 155 0.97 1600. A simple queueing approximation: at 50 percent utilization latency doubles, near 97 percent it is 32 times the service time. Plan headroom, not 100 percent use.

**Compare runs with medians**

```python
import statistics

a = [1.21, 1.19, 1.25, 1.22, 1.20]
b = [1.05, 1.42, 0.98, 1.39, 1.01]
print(statistics.median(a), statistics.median(b), round(max(b) - min(b), 2))
```

**Output:** 1.21 1.05 0.44. Option B has a better median but much more variation, so its p95 is worse; which matters depends on the SLO.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Load generation | Distributed Load Testing on AWS (solution), EC2 or ECS workers | Cloud Run jobs or GKE workers with Locust or k6 |
| Observing results | CloudWatch dashboards | Cloud Monitoring dashboards |

## Examples

**Python: percentiles, not averages**

```python
import statistics

lat = [120] * 90 + [400] * 8 + [3000] * 2
q = statistics.quantiles(lat, n=100)
print(round(statistics.mean(lat)), q[49], q[94], q[98])
```

**Output:** 200 120.0 400.0 3000.0. The average of 200 ms looks fine, but 1 in 50 requests takes about 3 seconds.

**Python: a fair micro-benchmark**

```python
import timeit

data = list(range(10000))
as_set = set(data)
t_list = min(timeit.repeat(lambda: 9999 in data, number=200, repeat=5))
t_set = min(timeit.repeat(lambda: 9999 in as_set, number=200, repeat=5))
print(t_list > 50 * t_set)
```

**Output:** True. Several repeats and the minimum time reduce noise; a set lookup is far faster than a list scan.

**SQL: compare two layouts on the same data**

```sql
CREATE TABLE ev AS SELECT i AS id, i % 50 AS tenant, random() AS v FROM range(300000) t(i);
COPY (SELECT * FROM ev ORDER BY tenant) TO 'sorted.parquet' (FORMAT parquet, ROW_GROUP_SIZE 10000);
COPY (SELECT * FROM ev ORDER BY id) TO 'unsorted.parquet' (FORMAT parquet, ROW_GROUP_SIZE 10000);
SELECT (SELECT count(DISTINCT row_group_id) FROM parquet_metadata('sorted.parquet') WHERE path_in_schema = 'tenant' AND CAST(stats_min_value AS INTEGER) <= 7 AND CAST(stats_max_value AS INTEGER) >= 7) AS sorted_groups, (SELECT count(DISTINCT row_group_id) FROM parquet_metadata('unsorted.parquet') WHERE path_in_schema = 'tenant' AND CAST(stats_min_value AS INTEGER) <= 7 AND CAST(stats_max_value AS INTEGER) >= 7) AS unsorted_groups;
```

**Result:** (1, 30). A filter on tenant 7 has to read 1 row group in the sorted file but all 30 in the unsorted one.

## Common Pitfalls

- One run, no warm-up, result cache on
- Toy data that has no skew
- Reporting averages instead of percentiles
- Benchmarking without cost

## Interview Questions

**1. How would you compare two warehouses for your workload?**

Same data and real queries, several runs, caches stated, percentiles, concurrency tests and cost per workload.

**2. Why report p95 and p99?**

Averages hide slow requests that users notice.

**3. What is the difference between a load test and a stress test?**

A load test checks expected traffic; a stress test increases load until the system breaks.

## Interview Answers in Depth

**How would you choose between two query engines for your company?**

**Strong answer:** Define the decision criteria first: latency for key dashboards, cost per month, concurrency, features, operations and team skills. Build a benchmark from real queries and data, run each engine with comparable sizing, caches off, several runs and realistic concurrency, and record percentiles and cost. Then run a short proof of concept with real users, because operations and developer experience matter as much as speed.

**Follow-up: the vendor's benchmark says it is three times faster.** Vendor benchmarks are tuned to their strengths; I trust only results on our workload.

**Trap:** running each query once with the result cache on.

**How do you load test a streaming pipeline?**

**Strong answer:** Replay or generate events at expected and peak rates, then above peak, measuring end-to-end latency, consumer lag, errors and resource use; test a spike and recovery after a consumer restart, and run a long soak test to catch leaks.

## Links

- Performance Tuning Method
- Monitoring, Alerting and SLAs
