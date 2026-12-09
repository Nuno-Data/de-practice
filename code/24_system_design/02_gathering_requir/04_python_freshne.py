# Gathering Requirements: Python: freshness drives the architecture

def style(freshness_seconds):
    if freshness_seconds < 60:
        return "streaming"
    if freshness_seconds < 3600:
        return "micro-batch"
    return "batch"

print([style(s) for s in (5, 900, 86400)])

# Output: ['streaming', 'micro-batch', 'batch']. Rough thresholds: the cheapest style that meets the need wins.
