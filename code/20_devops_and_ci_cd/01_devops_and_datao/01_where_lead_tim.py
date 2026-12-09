# DevOps and DataOps Principles: Where lead time goes

steps = {"code": 16, "wait_review": 30, "review": 2, "wait_test_env": 48, "test": 4, "wait_approval": 72, "deploy": 1}
waiting = sum(v for k, v in steps.items() if k.startswith("wait"))
print(sum(steps.values()), waiting, round(waiting / sum(steps.values()) * 100))

# Output: 173 150 87. Hours in total and in waiting: 87 percent of lead time is waiting, not work.
