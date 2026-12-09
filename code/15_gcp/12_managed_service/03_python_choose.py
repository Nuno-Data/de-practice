# Managed Service for Apache Airflow (formerly Cloud Composer) and Workflows: Python: choose an orchestrator

def choose(tasks, data_dependencies, http_steps):
    if tasks == 1:
        return "Cloud Scheduler"
    if http_steps and not data_dependencies:
        return "Workflows"
    return "Managed Airflow"

print(choose(1, False, False), choose(5, False, True), choose(20, True, False))

# Output: Cloud Scheduler Workflows Managed Airflow
