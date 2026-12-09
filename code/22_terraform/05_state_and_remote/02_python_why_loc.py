# State and Remote Backends: Python: why locking matters

state = {"serial": 41, "resources": {"bucket"}}
run_a = {**state, "resources": state["resources"] | {"dataset"}}
run_b = {**state, "resources": state["resources"] | {"topic"}}
final_without_lock = run_b
print(sorted(final_without_lock["resources"]), "dataset lost from state")

# Output: ['bucket', 'topic'] dataset lost from state. Two runs without a lock overwrite each other's state, and the dataset becomes unmanaged.
