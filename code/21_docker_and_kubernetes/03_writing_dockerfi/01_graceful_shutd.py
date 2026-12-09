# Writing Dockerfiles: Graceful shutdown in a job

import signal

state = {"stop": False, "done": []}

def on_term(signum, frame):
    state["stop"] = True

signal.signal(signal.SIGTERM, on_term)
for batch in range(5):
    if state["stop"]:
        break
    state["done"].append(batch)
    if batch == 2:
        signal.raise_signal(signal.SIGTERM)
print(state["done"], "committed, exiting cleanly")

# Output: [0, 1, 2] committed, exiting cleanly. The job finishes its current batch and stops instead of being killed mid-write.
