# Partitioning, Repartition and Coalesce: coalesce before or after heavy work

tasks, seconds, cores = 100, 10, 20
parallel_then_one = (tasks / cores) * seconds
coalesced_to_one = tasks * seconds
print(parallel_then_one, coalesced_to_one)

# Output: 50 seconds with the work in parallel, and 1000 when coalesce(1) forces the whole stage into one task.
