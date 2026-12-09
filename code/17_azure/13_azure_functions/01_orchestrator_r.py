# Azure Functions and Logic Apps: Orchestrator replay

history = {}
calls = []

def activity(name):
    if name not in history:
        calls.append(name)
        history[name] = f"{name}-done"
    return history[name]

def orchestrator(stop_after=None):
    for i, step in enumerate(["extract", "transform", "load"]):
        if stop_after == i:
            return "crash"
        activity(step)
    return "finished"

print(orchestrator(2), orchestrator(), calls)

# Output: crash finished ['extract', 'transform', 'load']. After the crash finished steps come from history.
