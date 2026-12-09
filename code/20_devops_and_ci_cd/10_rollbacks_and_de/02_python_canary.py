# Rollbacks and Deployment Strategies: Python: canary decision

baseline_error, canary_error = 0.010, 0.031
steps = [5, 25, 50, 100]
print("rollback" if canary_error > 2 * baseline_error else f"continue to {steps[1]} percent")

# Output: rollback
