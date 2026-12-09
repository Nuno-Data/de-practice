# MWAA and Step Functions: Python: retry schedule

interval, rate = 2, 2
print([interval * rate ** attempt for attempt in range(4)])

# Output: [2, 4, 8, 16]
