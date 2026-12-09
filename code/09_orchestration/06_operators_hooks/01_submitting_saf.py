# Operators, Hooks and Connections: Submitting safely twice

class Service:
    def __init__(self):
        self.jobs = {}
    def submit(self, job_id, sql):
        if job_id in self.jobs:
            return "attached"
        self.jobs[job_id] = sql
        return "started"

def job_id(dag, task, interval_start, version):
    return f"{dag}-{task}-{interval_start}-{version}"

service = Service()
key = job_id("sales", "build", "20260101", "v3")
print(service.submit(key, "SELECT 1"), service.submit(key, "SELECT 1"), len(service.jobs))

# Output: started attached 1
