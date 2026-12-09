# Running Airflow and Spark on Kubernetes: Executors lost to spot interruptions

import random

random.seed(7)
executors, rate = 40, 0.05
lost = sum(random.random() < rate for _ in range(executors))
print(lost, "executors lost; their shuffle data is recomputed unless decommissioning migrates it")

# Output: 2 executors lost with seed 7, as expected at a 5 percent rate: cheap capacity, but plan for recomputation.
