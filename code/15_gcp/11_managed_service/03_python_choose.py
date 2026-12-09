# Managed Service for Apache Spark (formerly Dataproc): Python: choose a deployment

def choose(custom_service, short_job):
    return "cluster" if custom_service else "serverless batch" if short_job else "compare both"

print(choose(False, True), choose(True, False))

# Output: serverless batch cluster
