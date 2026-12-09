# Blogs and Newsletters: Python: keep a reading queue manageable

queue = [("iceberg migration", 3, 15), ("kafka tiered storage", 2, 10), ("dbt mesh", 1, 20), ("data contracts", 3, 8), ("spark aqe internals", 2, 25)]
budget_minutes = 45
picked, used = [], 0
for title, priority, minutes in sorted(queue, key=lambda t: (-t[1], t[2])):
    if used + minutes <= budget_minutes:
        picked.append(title)
        used += minutes
print(picked, used)

# Output: ['data contracts', 'iceberg migration', 'kafka tiered storage'] 33. Highest priority first, shortest first within a priority, inside a 45-minute weekly budget.
