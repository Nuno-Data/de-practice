# Continuous Integration: Merge queue: two green changes can break main

main = {"rate": 0.23}
pr_a = lambda c: {**c, "rate": c["rate"] * 100}
pr_b = lambda c: {**c, "net": round(100 / (1 + c["rate"]), 2)}
print(pr_b(main)["net"], pr_b(pr_a(main))["net"])

# Output: 81.3 4.17. Each change passed alone, combined they give a wrong number. A merge queue tests them together.
