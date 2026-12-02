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

## Links

- Data Lineage
- Anomaly Detection
