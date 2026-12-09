# Anatomy of a Data Pipeline: Kill it anywhere

def run(crash_after=None, target=None, state=None):
    target, state = dict(target or {}), dict(state or {"done": set()})
    steps = ["publish", "save_state"]
    for step in steps:
        if step == "publish" and "d1" not in state["done"]:
            target["d1"] = 100
        if step == "save_state":
            state = {"done": state["done"] | {"d1"}}
        if crash_after == step:
            return target, state
    return target, state

target, state = run(crash_after="publish")
target, state = run(target=target, state=state)
print(target, state)

# Output: {'d1': 100} {'done': {'d1'}}. A crash between publication and state causes a repeat, and replacing the partition makes the repeat harmless.
