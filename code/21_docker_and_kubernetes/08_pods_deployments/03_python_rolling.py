# Pods, Deployments and Services: Python: rolling update bounds

import math

replicas, surge, unavailable = 10, "25%", "25%"
max_pods = replicas + math.ceil(replicas * int(surge[:-1]) / 100)
min_ready = replicas - math.floor(replicas * int(unavailable[:-1]) / 100)
print(max_pods, min_ready)

# Output: 13 8. Surge rounds up and unavailable rounds down, so at most 13 pods exist and at least 8 serve traffic.
