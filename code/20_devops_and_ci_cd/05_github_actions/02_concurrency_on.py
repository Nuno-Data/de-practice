# GitHub Actions: Concurrency: one deployment at a time

queue = ["deploy run 41", "deploy run 42", "deploy run 43"]
cancel_in_progress = False
print(queue[0] if not cancel_in_progress else queue[-1], "runs first, others wait")

# Output: deploy run 41 runs first, others wait. With cancel-in-progress the newest would replace older pull request runs instead.
