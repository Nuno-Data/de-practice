# BigQuery Fundamentals: Waves of work units

import math

def seconds(units, slots, per_unit):
    return math.ceil(units / slots) * per_unit

print(seconds(10_000, 500, 2), seconds(10_000, 2000, 2))

# Output: 40 10
