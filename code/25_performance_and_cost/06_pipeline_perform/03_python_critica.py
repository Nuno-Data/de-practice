# Pipeline Performance and Parallelism: Python: critical path of a DAG

from functools import lru_cache

dur = {"extract_a": 10, "extract_b": 25, "clean_a": 5, "join": 15, "report": 3}
deps = {"clean_a": ["extract_a"], "join": ["clean_a", "extract_b"], "report": ["join"]}

@lru_cache(None)
def finish(t):
    return dur[t] + max((finish(d) for d in deps.get(t, [])), default=0)

print(sum(dur.values()), finish("report"))

# Output: 58 43. Run serially the DAG takes 58 minutes; with parallelism it takes 43, the critical path extract_b, join, report. Speeding up extract_a would not help.
