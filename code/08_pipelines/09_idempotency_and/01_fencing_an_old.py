# Idempotency and Reprocessing: Fencing an old run

target = {"value": None, "run": 0}

def write(run, value):
    if run < target["run"]:
        return "rejected"
    target.update(value=value, run=run)
    return "written"

print(write(2, "new"), write(1, "late result of old run"), target["value"])

# Output: written rejected new
