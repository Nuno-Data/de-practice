# Anomaly Detection: Category share drift (population stability index)

from math import log

before = {"web": 0.6, "app": 0.3, "store": 0.1}
after = {"web": 0.4, "app": 0.5, "store": 0.1}
psi = sum((after[k] - before[k]) * log(after[k] / before[k]) for k in before)
print(round(psi, 3), "significant" if psi > 0.2 else "small")

# Output: 0.183 small. A common rule of thumb calls above 0.2 a significant shift, so this one is close.
