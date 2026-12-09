# What dbt Does: Critical path

minutes = {"stg_a": 2, "stg_b": 5, "int_x": 4, "fct": 6, "dim": 3}
needs = {"stg_a": [], "stg_b": [], "int_x": ["stg_a", "stg_b"], "fct": ["int_x"], "dim": ["stg_a"]}
done = {}
for node in ["stg_a", "stg_b", "int_x", "fct", "dim"]:
    done[node] = minutes[node] + max((done[n] for n in needs[node]), default=0)
print(sum(minutes.values()), max(done.values()), max(done, key=done.get))

# Output: 20 15 fct. Twenty minutes of work, and fifteen at best with enough threads.
