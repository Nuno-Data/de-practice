# Pods, Deployments and Services: Python: round robin across ready pods

from itertools import cycle

ready = cycle(["pod-a", "pod-c"])
print([next(ready) for _ in range(4)])

# Output: ['pod-a', 'pod-c', 'pod-a', 'pod-c']. pod-b failed its readiness probe and gets no traffic.
