# Compute: Clusters, Pools, Serverless: Estimate stage time

def stage_minutes(shuffle_gb, task_mb, cores, seconds_per_task):
    tasks = shuffle_gb * 1024 / task_mb
    return round(tasks), round(tasks / cores * seconds_per_task / 60, 1)

print(stage_minutes(400, 136, 64, 20), stage_minutes(400, 136, 128, 20))

# Output: (3012, 15.7) (3012, 7.8)
