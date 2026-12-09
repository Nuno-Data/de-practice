# Architecture: Driver, Executors, Cluster Manager: Estimate task slots

executors, cores, task_cpus = 4, 4, 1
print(executors * (cores // task_cpus))

# Output: 16 tasks can run at once.
