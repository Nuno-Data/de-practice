# MWAA and Step Functions: Python: a small state machine

transitions = {"extract": "load", "load": "check", "check": "done"}
state, visited = "extract", []
while state != "done":
    visited.append(state)
    state = transitions[state]
print(visited)

# Output: ['extract', 'load', 'check']
