# Monitoring, Security and Certification: Python: plan study by exam weight

weights = {"design": 22, "ingest": 25, "store": 20, "use": 15, "operate": 18}
print({area: round(40 * weight / 100, 1) for area, weight in weights.items()})

# Output: a 40-hour plan with 8.8, 10.0, 8.0, 6.0 and 7.2 hours
