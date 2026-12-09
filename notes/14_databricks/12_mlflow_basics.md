# MLflow Basics

## Summary

MLflow helps track experiments, package models and manage versions. Data engineers should preserve **data versions, features, code, metrics and ownership**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Experiment | Group of runs |
| Run | Parameters, metrics and artifacts |
| Model | Packaged model |
| Registry | Governed versions |
| Alias | Named reference to a version |

- Reproducibility needs data and code as well as model files
- A good metric does not prove safe production behavior

## Deep Dive

**Why a data engineer should care**

You deliver features, schedule training and scoring, and are called when predictions are wrong. MLflow holds the link between a model and its data, code and parameters. Without the link, "why did the model change in March?" has no answer.

**Four parts**

Tracking: parameters, metrics, artifacts per run. Models: a package with flavor, signature and environment. Registry: named versions, in Unity Catalog with permissions and lineage. Deployment: batch, streaming or endpoint. Recent versions add tracing and evaluation for generative AI applications.

**What to log always**

Code commit, data version (Delta version or snapshot for each table), feature list, parameters, random seed, metrics on a held-out period, environment, owner and purpose. With Delta time travel the training data can be read again, as long as retention allows. For important models, copy or tag the data.

**Signature**

Input and output schema of the model. Inference with a missing column or wrong type fails early instead of giving wrong numbers. It is a contract, like a table's.

**Aliases instead of stages**

In Unity Catalog, versions get aliases such as champion and challenger. The scoring job loads models:/catalog.schema.model@champion. Promotion moves the alias, rollback moves it back, no code change. The old stages (Staging, Production) belong to the earlier registry.

**Leakage, the engineer's version**

A feature computed with data from after the prediction moment makes excellent metrics in training and failure in production. Point-in-time correct joins: for each label time take the latest feature value known before. Same as a Type 2 join. A very common interview link between data engineering and ML.

**Training-serving skew**

Training computes average order value in SQL, serving in Python with different null handling. Predictions differ. Remedy: one feature definition used by both, feature store or functions in the catalog, and a test comparing both on the same rows.

**Batch scoring**

Often enough. Load the model as a UDF, score a partition, write predictions with model version, data version and time. Idempotent by date. Real-time endpoints only when the decision needs it: they bring latency, scaling and monitoring duties.

**Monitoring**

Input drift (distribution of features), output drift, actual performance when labels arrive (delayed!), volume, latency, cost. Compare with the training distribution, and alert on business effect. Retraining automatically on drift may learn from broken data, so validate the data first.

**Promotion gate**

A new version must beat the champion on recent data, pass checks per important segment, have owner approval and a rollback. Average accuracy can rise while one country gets much worse.

**Point-in-time join prevents leakage**

```sql
CREATE OR REPLACE TABLE labels AS SELECT * FROM (VALUES (1, DATE '2026-01-10', 1)) AS t(customer, label_at, churned);
CREATE OR REPLACE TABLE feat AS SELECT * FROM (VALUES (1, DATE '2026-01-05', 8), (1, DATE '2026-01-12', 0)) AS t(customer, known_at, logins);
SELECT (SELECT ARG_MAX(logins, known_at) FROM feat WHERE customer = 1) AS leaking,
       (SELECT ARG_MAX(f.logins, f.known_at) FROM feat AS f JOIN labels AS l USING (customer) WHERE f.known_at <= l.label_at) AS correct;
```

**Result:** 0 leaks a value from after the label, and 8 is what was known.

**A gate that looks at segments**

```python
champion = {"PT": 0.80, "ES": 0.78}
challenger = {"PT": 0.90, "ES": 0.60}
weights = {"PT": 900, "ES": 100}
def avg(m): return round(sum(m[k] * weights[k] for k in m) / sum(weights.values()), 3)
worse = [k for k in champion if challenger[k] < champion[k] - 0.02]
print(avg(champion), avg(challenger), worse)
```

**Output:** 0.798 0.87 ['ES']. The average improves and the gate still stops promotion.

## AWS and GCP

| Need | AWS alternative | GCP alternative |
|---|---|---|
| Experiments and models | SageMaker | Vertex AI and current Google Cloud AI services |
| Artifact storage | S3 | Cloud Storage |

## Examples

**Python: a small experiment record (simulation)**

```python
import hashlib, json

data = [(1, 2), (2, 4), (3, 6)]
slope = sum(y / x for x, y in data) / len(data)
error = sum(abs(y - slope * x) for x, y in data) / len(data)
record = {"data_hash": hashlib.sha256(json.dumps(data).encode()).hexdigest()[:8], "slope": slope, "mae": error}
print(len(record["data_hash"]), record["slope"], record["mae"])
```

**Output:** 8 2.0 0.0

**Python: compare eligible runs**

```python
runs = [{"id": "r1", "mae": 4, "safe": True}, {"id": "r2", "mae": 3, "safe": False}, {"id": "r3", "mae": 3.5, "safe": True}]
print(min((run for run in runs if run["safe"]), key=lambda run: run["mae"])["id"])
```

**Output:** r3

**Python: detect training-serving differences**

```python
training, serving = {"age": "int", "city": "str"}, {"age": "str", "city": "str"}
print([name for name in training if training[name] != serving.get(name)])
```

**Output:** ['age']

**MLflow tracking**

```text
import mlflow

with mlflow.start_run():
    mlflow.log_param("rows", 1000)
    mlflow.log_metric("mae", 3.5)
```

## Common Pitfalls

- Saving only the best model
- Training without a data version
- Promoting from one metric alone

## Interview Questions

**1. What does a run store?**

Parameters, metrics, artifacts and related metadata.

**2. Why record data versions?**

To reproduce and explain training.

**3. What is a model registry?**

A governed catalog of model versions.

## Interview Answers in Depth

**How do you make a model reproducible?**

**Strong answer:** Commit, data versions, feature code, parameters, seed, environment and metrics logged in one run, model with signature registered, training data retained or tagged. Then I rerun it and compare.

**Follow-up: the Delta version was vacuumed?** Then it is not reproducible, so tagged copies or longer retention are part of the design.

**What is data leakage?**

**Strong answer:** Training uses information not available at prediction time, such as later features or aggregates over the full period. I use point-in-time joins, time-based splits, and suspect results that are too good.

**Trap:** random split on time-dependent data.

**How do you deploy and roll back a model?**

**Strong answer:** Alias champion in the registry, scoring loads by alias and records the version. Rollback moves the alias, and affected predictions are recomputed from the recorded version.

## Links

- Data Lineage
- Anomaly Detection
