# Gathering Requirements: Python: turn answers into SLOs

answers = {"freshness_min": 60, "ready_by": "07:00", "max_late_days": 3, "pii": True}
slos = [f"95 percent of events visible within {answers['freshness_min']} minutes", f"daily marts ready by {answers['ready_by']}", f"accept corrections up to {answers['max_late_days']} days late"]
if answers["pii"]:
    slos.append("PII masked outside the restricted zone")
print(len(slos), slos[-1])

# Output: 4 PII masked outside the restricted zone
