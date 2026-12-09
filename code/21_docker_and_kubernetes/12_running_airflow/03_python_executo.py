# Running Airflow and Spark on Kubernetes: Python: executor pod memory

def pod_memory_mib(executor_mib, factor=0.10, minimum=384):
    return executor_mib + max(int(executor_mib * factor), minimum)

print(pod_memory_mib(2048), pod_memory_mib(8192))

# Output: 2432 9011. Small executors get the 384 MiB minimum, larger ones 10 percent.
