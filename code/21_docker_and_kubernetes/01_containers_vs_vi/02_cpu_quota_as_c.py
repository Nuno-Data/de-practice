# Containers vs Virtual Machines: CPU quota as cgroups apply it

period_us, quota_us = 100_000, 150_000
print(quota_us / period_us, "CPUs")
demand_ms = 400
per_period = quota_us / 1000
print(round(demand_ms / per_period * period_us / 1000), "ms wall time for 400 ms of CPU work")

# Output: 1.5 CPUs, then 267 ms wall time. That is the best case for parallel work: 400 ms of CPU spread over 1.5 CPUs. A single thread can never use more than one CPU, so it needs 400 ms either way.
