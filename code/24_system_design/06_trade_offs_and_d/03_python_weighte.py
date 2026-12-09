# Trade-offs and Decision Records: Python: weighted decision matrix

weights = {"meets_latency": 0.35, "cost": 0.25, "team_skills": 0.2, "operations": 0.2}
options = {"managed streaming": {"meets_latency": 9, "cost": 5, "team_skills": 7, "operations": 9}, "self-hosted Kafka + Flink": {"meets_latency": 9, "cost": 7, "team_skills": 4, "operations": 3}, "micro-batch": {"meets_latency": 6, "cost": 9, "team_skills": 9, "operations": 8}}
scores = {o: round(sum(weights[k] * v for k, v in s.items()), 2) for o, s in options.items()}
print(scores)

# Output: {'managed streaming': 7.6, 'self-hosted Kafka + Flink': 6.3, 'micro-batch': 7.75}. Close scores mean the decision depends on how strict the latency requirement really is.
