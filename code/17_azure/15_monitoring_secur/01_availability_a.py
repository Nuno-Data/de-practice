# Monitoring, Security and Certification: Availability and freshness together

checks = [("ok", 10), ("ok", 12), ("ok", 400), ("failed", 10), ("ok", 11)]
ran = sum(s == "ok" for s, _ in checks) / len(checks)
useful = sum(s == "ok" and rows_ok for s, rows_ok in [(s, age <= 60) for s, age in checks]) / len(checks)
print(round(ran * 100), round(useful * 100))

# Output: 80 60. Jobs were green 80 percent of the time, but data was good and fresh only 60 percent.
