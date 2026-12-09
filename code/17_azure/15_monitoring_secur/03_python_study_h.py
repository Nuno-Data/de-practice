# Monitoring, Security and Certification: Python: study hours by weight

weights = {"environment": 17.5, "governance": 17.5, "process": 32.5, "deploy": 32.5}
print({k: round(40 * v / 100, 1) for k, v in weights.items()})

# Output: environment 7.0, governance 7.0, process 13.0 and deploy 13.0 hours in a 40-hour plan for DP-750, using the middle of each range
