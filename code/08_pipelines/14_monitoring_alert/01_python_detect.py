# Monitoring, Alerting and SLAs: Python: detect unusual volume

from statistics import median

history, today = [100, 105, 98, 102, 99], 60
center = median(history)
deviation = median(abs(value - center) for value in history)
print(center, deviation, abs(today - center) > 5 * max(deviation, 1))

# Output: 100 2 True. Seasonal data needs a comparable baseline.
