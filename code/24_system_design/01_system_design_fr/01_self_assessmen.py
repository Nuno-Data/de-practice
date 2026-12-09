# System Design Framework: Self-assessment of a practice answer

rubric = {"requirements": 4, "estimates": 3, "end_to_end": 4, "depth": 2, "trade_offs": 3, "operations": 2, "communication": 4}
weakest = sorted(rubric, key=rubric.get)[:2]
print(round(sum(rubric.values()) / len(rubric), 2), weakest)

# Output: 3.14 ['depth', 'operations']. Score each practice session from 1 to 5 and train the weakest dimensions.
