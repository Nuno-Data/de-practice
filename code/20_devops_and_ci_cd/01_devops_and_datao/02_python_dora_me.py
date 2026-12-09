# DevOps and DataOps Principles: Python: DORA metrics from deployment records

deploys = [("2026-12-01", False, 0), ("2026-12-01", True, 45), ("2026-12-02", False, 0), ("2026-12-03", False, 0), ("2026-12-04", True, 15)]
days = len({d for d, _, _ in deploys})
failures = [m for _, failed, m in deploys if failed]
print(round(len(deploys) / days, 2), round(len(failures) / len(deploys) * 100), sum(failures) / len(failures))

# Output: 1.25 deploys per day, 40 percent change failure rate, 30.0 minutes to recover
