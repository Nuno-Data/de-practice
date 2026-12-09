# GitLab CI, Azure DevOps and Cloud Build: Stages and needs: earliest start

from functools import cache

jobs = {"lint": (2, []), "unit": (5, []), "build": (4, ["unit"]), "docs": (8, []), "deploy": (3, ["build", "lint"])}

@cache
def finish(j):
    minutes, deps = jobs[j]
    return max((finish(d) for d in deps), default=0) + minutes

print(finish("deploy"), max(finish(j) for j in jobs))

# Output: 12 12. With needs, deploy finishes at minute 12 without waiting for docs. Strict stages would wait for the slowest job of each stage.
