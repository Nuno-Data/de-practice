# Workload Management and Concurrency: Waiting near full usage

def wait_factor(usage):
    return round(usage / (1 - usage), 1)

print({u: wait_factor(u) for u in (0.5, 0.8, 0.9, 0.95)})

# Output: {0.5: 1.0, 0.8: 4.0, 0.9: 9.0, 0.95: 19.0}. A simple one-server model, useful for intuition.
