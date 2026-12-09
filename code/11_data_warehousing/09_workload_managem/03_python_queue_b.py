# Workload Management and Concurrency: Python: queue by priority

import heapq

queue = []
for order, (priority, name) in enumerate([(2, "report"), (1, "critical"), (2, "explore")]):
    heapq.heappush(queue, (priority, order, name))
print([heapq.heappop(queue)[2] for _ in range(3)])

# Output: ['critical', 'report', 'explore']
