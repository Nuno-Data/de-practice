# Deployment, CI and Slim CI: What will be built?

prod = {"stg": "a1", "int": "b1", "fct": "c1", "dim": "d1"}
branch = {"stg": "a1", "int": "b2", "fct": "c1", "dim": "d1", "new": "e1"}
children = {"stg": ["int", "dim"], "int": ["fct"], "fct": [], "dim": [], "new": []}
modified = [n for n in branch if prod.get(n) != branch[n]]
build = set(modified)
for n in modified:
    build |= set(children[n])
print(sorted(modified), sorted(build), sorted(set(branch) - build))

# Output: ['int', 'new'] ['fct', 'int', 'new'] ['dim', 'stg']. The last list is read from production by deferral.
