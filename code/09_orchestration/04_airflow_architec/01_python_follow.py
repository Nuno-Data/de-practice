# Airflow Architecture: Python: follow a simplified task lifecycle

allowed = {
    "scheduled": {"queued"},
    "queued": {"running"},
    "running": {"success", "failed", "up_for_retry", "deferred"},
    "up_for_retry": {"scheduled"},
    "deferred": {"scheduled"},
}

path = ["scheduled", "queued", "running", "up_for_retry", "scheduled", "queued", "running", "success"]
print(all(after in allowed[before] for before, after in zip(path, path[1:])))

# Output: True. Real Airflow has more states.
