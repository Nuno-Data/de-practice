# Monitoring, Security and Certification: Error budget in days

for slo in (0.99, 0.95):
    print(slo, round(90 * (1 - slo), 1))

# Output: 0.99 0.9, then 0.95 4.5 days of 90
