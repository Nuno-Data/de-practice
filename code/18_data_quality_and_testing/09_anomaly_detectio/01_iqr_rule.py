# Anomaly Detection: IQR rule

from statistics import quantiles

history = [100, 102, 98, 101, 99, 97, 103, 500]
q1, _, q3 = quantiles(history, n=4)
low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
print(round(low, 1), round(high, 1), [x for x in (95, 140) if not low <= x <= high])

# Output: 91.5 109.5 [140]. The old spike of 500 does not widen the range.
