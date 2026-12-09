# Monitoring, Security and Certification: Error budget

slo, periods = 0.98, 30 * 24
budget = round((1 - slo) * periods, 1)
print(budget, round(budget - 9, 1))

# Output: 14.4 5.4. With 98 percent hourly freshness in a month 14.4 hours may fail, and after 9 failed hours 5.4 remain.
