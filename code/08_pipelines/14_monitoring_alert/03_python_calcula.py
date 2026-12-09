# Monitoring, Alerting and SLAs: Python: calculate an error budget

slo, opportunities, failures = 0.99, 1000, 4
allowed = round(opportunities * (1 - slo))
print(allowed, allowed - failures)

# Output: 10 allowed failures, with 6 remaining
