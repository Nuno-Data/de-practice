# Microsoft Fabric and OneLake: Python: smoothing over 24 hours

cu_seconds = 345_600
per_second = cu_seconds / 86_400
for capacity in (2, 8, 64):
    print(capacity, round(per_second / capacity * 100, 1))

# Output: 2 200.0, 8 50.0, 64 6.2. Percent of capacity used by one background job.
