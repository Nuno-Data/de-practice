# Jobs and Workflows: Python: choose tasks to repair

dependencies = {"clean": {"ingest"}, "quality": {"clean"}, "publish": {"quality"}}
repair = {"clean"}
while True:
    extra = {task for task, parents in dependencies.items() if parents & repair} - repair
    if not extra:
        break
    repair |= extra
print(sorted(repair))

# Output: clean, publish and quality need to run.
