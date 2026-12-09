# Cloud Run and Cloud Run functions: Instances and connections

import math

def plan(rps, seconds, concurrency, pool, db_limit):
    instances = math.ceil(rps * seconds / concurrency)
    return instances, instances * pool, db_limit // pool

print(plan(100, 2, 20, 5, 90))

# Output: (10, 50, 18). Instances needed, connections used, and the maximum instances that the database allows.
