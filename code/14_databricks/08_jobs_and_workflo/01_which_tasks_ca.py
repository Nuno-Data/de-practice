# Jobs and Workflows: Which tasks can be repaired safely?

tasks = {"extract": ("success", "reads param"), "clean": ("failed", "reads param"), "report": ("skipped", "reads now")}
rerun = [t for t, (s, _) in tasks.items() if s != "success"]
risky = [t for t in rerun if tasks[t][1] == "reads now"]
print(rerun, risky)

# Output: ['clean', 'report'] ['report']
