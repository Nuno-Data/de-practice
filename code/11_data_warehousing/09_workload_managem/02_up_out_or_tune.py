# Workload Management and Concurrency: Up, out, or tune?

def advise(queue_s, run_s, goal_s, cpu_busy=True):
    if queue_s + run_s <= goal_s:
        return "fine"
    if not cpu_busy:
        return "check locks"
    return "tune or scale up" if run_s > goal_s else "scale out or isolate"

for case in [(1, 40, 10), (25, 4, 10), (0, 3, 10), (2, 30, 10, False)]:
    print(advise(*case))

# Output: tune or scale up, scale out or isolate, fine, check locks, each on its own line
