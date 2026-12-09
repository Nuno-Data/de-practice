# Running Airflow and Spark on Kubernetes: PySpark needs more overhead

def executor_pod_mib(heap, overhead_factor=0.10, pyspark_mib=0, minimum=384):
    return heap + max(int(heap * overhead_factor), minimum) + pyspark_mib

jvm_only = executor_pod_mib(4096)
pyspark = executor_pod_mib(4096, overhead_factor=0.4)
print(jvm_only, pyspark)

# Output: 4505 5734. With an overhead factor of 0.4 for Python workers, the pod requests about 1.2 GiB more than a pure JVM job.
