# Anomaly Detection: Python: median and MAD resist a past spike

from statistics import median, mean, stdev

history = [100, 102, 98, 101, 99, 500]
today = 140
mad = median(abs(x - median(history)) for x in history)
print(round((today - mean(history)) / stdev(history), 1), round((today - median(history)) / (1.4826 * mad), 1))

# Output: -0.2 17.8. The old spike hides the anomaly from the z-score, the robust score finds it.
