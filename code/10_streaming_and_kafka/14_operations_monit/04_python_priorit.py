# Operations, Monitoring and Consumer Lag: Python: prioritize alerts

def severity(offline, below_minimum, under_replicated):
    if offline or below_minimum:
        return "critical"
    return "warning" if under_replicated else "ok"

print(severity(0, 1, 3), severity(0, 0, 2), severity(0, 0, 0))

# Output: critical warning ok
