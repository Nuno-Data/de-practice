# Finding Bottlenecks: Classify a symptom

def diagnose(cpu, max_over_median, spill_gb, queue_min):
    if queue_min > 5:
        return "waiting for capacity"
    if max_over_median > 5:
        return "skew or a huge file"
    if spill_gb > 0:
        return "memory per task too small"
    return "compute bound" if cpu > 0.8 else "waiting on I/O or an external system"

print([diagnose(0.9, 1.2, 0, 0), diagnose(0.3, 12, 0, 0), diagnose(0.6, 1.5, 40, 0), diagnose(0.2, 1.1, 0, 0)])

# Output: ['compute bound', 'skew or a huge file', 'memory per task too small', 'waiting on I/O or an external system']
