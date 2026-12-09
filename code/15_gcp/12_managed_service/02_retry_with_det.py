# Managed Service for Apache Airflow (formerly Cloud Composer) and Workflows: Retry with deterministic job identity

jobs = {}

def submit(job_id):
    if job_id in jobs:
        return "attached"
    jobs[job_id] = "running"
    return "started"

job_id = "sales__load__2026-01-10"
print(submit(job_id), submit(job_id), len(jobs))

# Output: started attached 1
