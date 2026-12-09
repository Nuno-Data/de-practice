# Security and Cost Management: Unit cost tells a different story

months = {"Jan": (10_000, 2_000_000), "Feb": (12_000, 3_000_000), "Mar": (13_000, 2_600_000)}
print({m: round(cost / orders * 1000, 2) for m, (cost, orders) in months.items()})

# Output: {'Jan': 5.0, 'Feb': 4.0, 'Mar': 5.0}. The total rises each month, while efficiency improved in February and fell back in March.
