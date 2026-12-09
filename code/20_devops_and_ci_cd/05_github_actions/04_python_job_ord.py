# GitHub Actions: Python: job order from needs

from graphlib import TopologicalSorter

needs = {"lint": [], "test": ["lint"], "build": ["test"], "deploy_staging": ["build"], "deploy_prod": ["deploy_staging"]}
print(list(TopologicalSorter(needs).static_order()))

# Output: ['lint', 'test', 'build', 'deploy_staging', 'deploy_prod']
