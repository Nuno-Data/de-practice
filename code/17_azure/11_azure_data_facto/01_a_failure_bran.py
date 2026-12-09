# Azure Data Factory: A failure branch can hide a failure

def pipeline(copy_ok, has_fail_activity):
    if copy_ok:
        return "Succeeded"
    return "Failed" if has_fail_activity else "Succeeded"

print(pipeline(False, False), pipeline(False, True))

# Output: Succeeded Failed. Simplified: the error handler worked, so the pipeline looks fine without a Fail activity.
