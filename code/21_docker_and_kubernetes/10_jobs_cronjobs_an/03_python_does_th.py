# Jobs, CronJobs and Resource Limits: Python: does the pod fit on the node

node_free = {"cpu_m": 3500, "mem_mi": 6144}
pod = {"cpu_m": 1000, "mem_mi": 2048}
print(min(node_free["cpu_m"] // pod["cpu_m"], node_free["mem_mi"] // pod["mem_mi"]))

# Output: 3. The scheduler uses requests, not real usage, so three pods fit.
