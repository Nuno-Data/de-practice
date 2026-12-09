# Compute: Clusters, Pools, Serverless: Python: choose a starting option

def choose(sql_only, needs_rdd, scheduled):
    if sql_only:
        return "SQL warehouse"
    if needs_rdd:
        return "classic compute"
    return "serverless job" if scheduled else "serverless notebook"

print(choose(True, False, False), choose(False, True, True), choose(False, False, True))

# Output: SQL warehouse, classic compute, serverless job
