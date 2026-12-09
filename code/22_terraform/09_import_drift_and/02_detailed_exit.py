# Import, Drift and Refactoring: Detailed exit codes for a drift job

def drift_status(exit_code):
    return {0: "no changes", 1: "error", 2: "drift or pending changes: alert"}[exit_code]

print([drift_status(c) for c in (0, 2, 1)])

# Output: ['no changes', 'drift or pending changes: alert', 'error']. terraform plan -detailed-exitcode in a nightly job.
