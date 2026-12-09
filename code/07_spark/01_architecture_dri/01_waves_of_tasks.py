# Architecture: Driver, Executors, Cluster Manager: Waves of tasks

import math

executors, cores, tasks, seconds = 5, 4, 200, 6
slots = executors * cores
print(slots, math.ceil(tasks / slots), math.ceil(tasks / slots) * seconds)

# Output: 20 slots, 10 waves and about 60 seconds, if all tasks were equal.
