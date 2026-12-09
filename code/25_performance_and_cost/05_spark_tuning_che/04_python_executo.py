# Spark Tuning Checklist: Python: executor sizing

node_cores, node_mem_gb, nodes = 16, 128, 10
cores_per_exec = 5
execs_per_node = (node_cores - 1) // cores_per_exec
mem_per_exec = (node_mem_gb - 8) / execs_per_node
heap = round(mem_per_exec / 1.1)
print(execs_per_node * nodes - 1, heap)

# Output: 29 36. Leave a core and some memory for the operating system, subtract one executor for the driver, and keep about 10 percent for memory overhead. A classic rule of thumb for YARN; managed platforms often size this for you.
