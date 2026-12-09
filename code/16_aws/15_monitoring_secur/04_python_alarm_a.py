# Monitoring, Security and Certification: Python: alarm after repeated breaches

values, limit = [1, 8, 9, 2], 5
print(any(all(value > limit for value in values[i:i + 2]) for i in range(len(values) - 1)))

# Output: True
