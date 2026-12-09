# Jobs, CronJobs and Resource Limits: Python: QoS class

def qos(requests, limits):
    if not requests and not limits:
        return "BestEffort"
    if limits and requests == limits and {"cpu", "memory"} <= limits.keys():
        return "Guaranteed"
    return "Burstable"

print(qos({}, {}), qos({"cpu": "1", "memory": "2Gi"}, {"cpu": "1", "memory": "2Gi"}), qos({"cpu": "1", "memory": "2Gi"}, {"memory": "2Gi"}))

# Output: BestEffort Guaranteed Burstable
