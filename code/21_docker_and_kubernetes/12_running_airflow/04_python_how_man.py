# Running Airflow and Spark on Kubernetes: Python: how many executors fit

node_mem_mib, node_cores, reserved_mib = 32768, 8, 2048
exec_mem, exec_cores = 9011, 2
print(min((node_mem_mib - reserved_mib) // exec_mem, node_cores // exec_cores))

# Output: 3. Memory, not CPU, limits this node to three executors.
