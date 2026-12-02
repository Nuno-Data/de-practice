# Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native: Python: apply a simple decision rule

def choose(tasks, dependencies, event_driven):
    if tasks == 1 and not dependencies and not event_driven:
        return "simple scheduler"
    if event_driven and tasks < 10:
        return "consider a cloud workflow"
    return "compare orchestrators"

print(choose(1, False, False), "|", choose(20, True, False))

# Output: simple scheduler, then compare orchestrators
