# Monitoring, Security and Certification: Python: alert after two bad checks

checks = [True, False, True, False, False]
print(any(not a and not b for a, b in zip(checks, checks[1:])))

# Output: True
