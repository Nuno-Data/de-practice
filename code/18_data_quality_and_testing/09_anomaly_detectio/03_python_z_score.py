# Anomaly Detection: Python: z-score

from statistics import mean, stdev

history = [1000, 980, 1020, 990, 1010, 1005, 995]
today = 1210
z = (today - mean(history)) / stdev(history)
print(round(z, 1), abs(z) > 3)

# Output: 15.9 True
