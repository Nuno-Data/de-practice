# System Design Framework: Python: time budget

budget = {"clarify": 8, "estimate": 4, "high level": 10, "deep dives": 18, "operations": 7, "wrap up": 3}
print(sum(budget.values()), max(budget, key=budget.get))

# Output: 50 deep dives. Most time goes to the hard parts, not drawing boxes.
