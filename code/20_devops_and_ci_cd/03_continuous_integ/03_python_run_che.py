# Continuous Integration: Python: run cheap checks first

checks = [("unit tests", 120, 0.10), ("lint", 10, 0.30), ("integration", 600, 0.05), ("format", 5, 0.20)]
print([name for name, seconds, fail_rate in sorted(checks, key=lambda c: c[1] / c[2])])

# Output: ['format', 'lint', 'unit tests', 'integration']. Ordered by seconds per expected failure found.
