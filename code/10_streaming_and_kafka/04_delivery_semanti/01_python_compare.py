# Delivery Semantics: Python: compare commit order

def run(commit_first):
    committed, processed, crashed = 0, [], False
    while committed < 1:
        if commit_first:
            committed = 1
        else:
            processed.append("e1")
        if not crashed:
            crashed = True
            continue
        if not commit_first:
            committed = 1
    return processed

print(run(True), run(False))

# Output: [] ['e1', 'e1']. The first loses an event, and the second repeats it.
