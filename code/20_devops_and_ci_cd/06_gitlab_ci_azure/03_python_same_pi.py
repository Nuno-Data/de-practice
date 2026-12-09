# GitLab CI, Azure DevOps and Cloud Build: Python: same pipeline, different syntax

pipeline = [("lint", []), ("test", ["lint"]), ("deploy", ["test"])]
gitlab = {name: {"stage": name, "needs": deps} for name, deps in pipeline}
cloudbuild = [{"id": name, "waitFor": deps or ["-"]} for name, deps in pipeline]
print(gitlab["deploy"], cloudbuild[0])

# Output: {'stage': 'deploy', 'needs': ['test']} {'id': 'lint', 'waitFor': ['-']}. In Cloud Build, waitFor ["-"] starts a step at once.
