# Interview Process and Study Plan: Python: track study progress against the plan

plan = {"sql": 40, "python": 30, "modeling": 15, "spark": 15, "design": 10, "behavioral": 10}
done = {"sql": 34, "python": 12, "modeling": 15, "spark": 4, "design": 6, "behavioral": 2}
pct = {k: round(100 * done[k] / plan[k]) for k in plan}
print(sorted(pct, key=pct.get)[:3], pct["sql"])

# Output: ['behavioral', 'spark', 'python'] 85. Spend the next week on the three weakest areas, not on SQL again.
