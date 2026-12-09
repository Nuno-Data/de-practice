# Types of Data Tests: Python: severity decides the action

results = [("unique_id", "error", 0), ("amount_positive", "error", 1), ("method_known", "warn", 3)]
blocking = [n for n, sev, fails in results if sev == "error" and fails]
warnings = [n for n, sev, fails in results if sev == "warn" and fails]
print(blocking, warnings)

# Output: ['amount_positive'] ['method_known']
