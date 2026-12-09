# Gathering Requirements: From requirements to SLOs and checks

requirements = [("freshness", "orders visible within 15 min", "max(now - loaded_at) < 15 min"), ("completeness", "orders match source daily", "abs(source_count - target_count) = 0"), ("retention", "raw kept 2 years", "lifecycle rule 730 days")]
for kind, text, check in requirements:
    print(f"{kind}: {check}")

# Output: freshness: max(now - loaded_at) < 15 min / completeness: abs(source_count - target_count) = 0 / retention: lifecycle rule 730 days. Each requirement becomes something you can monitor.
