# DAGs, Tasks and Dependencies: The critical path and the hidden success

minutes = {"extract": 10, "load_a": 20, "load_b": 30, "load_c": 50, "report": 5}
upstream = {"extract": [], "load_a": ["extract"], "load_b": ["extract"], "load_c": ["extract"], "report": ["load_a", "load_b", "load_c"]}

def total(minutes):
    finish = {}
    for task in minutes:
        finish[task] = minutes[task] + max((finish[u] for u in upstream[task]), default=0)
    return max(finish.values())

print(total(minutes), total({**minutes, "load_a": 1}), total({**minutes, "load_c": 25}))
states = {"load": "failed", "cleanup": "success"}
leaves = ["cleanup"]
print(all(states[x] == "success" for x in leaves))

# Output: 65 65 45, then True: judged only by its last task, a run with a failed load looks successful.
