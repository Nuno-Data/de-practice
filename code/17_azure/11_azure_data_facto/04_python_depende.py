# Azure Data Factory: Python: dependency conditions (simulation)

def runs(condition, upstream):
    return condition == "Completed" and upstream in ("Succeeded", "Failed") or condition == upstream

print(runs("Succeeded", "Failed"), runs("Failed", "Failed"), runs("Completed", "Failed"))

# Output: False True True
