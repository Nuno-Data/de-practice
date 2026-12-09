# Sensors and Event-Driven Triggers: Duplicate events, incomplete files and a lost event

ledger, runs = set(), []

def on_event(name, version, complete):
    run_id = f"{name}@{version}"
    if not complete or run_id in ledger:
        return "ignored"
    ledger.add(run_id)
    runs.append(run_id)
    return "started"

events = [("a.csv", 1, True), ("a.csv", 1, True), ("b.csv", 1, False)]
print([on_event(*e) for e in events])
storage = {"a.csv@1": True, "b.csv@1": True, "c.csv@1": True}
for key in sorted(k for k, done in storage.items() if done and k not in ledger):
    on_event(*key.split("@"), True)
print(runs)

# Output: ['started', 'ignored', 'ignored'], then ['a.csv@1', 'b.csv@1', 'c.csv@1']. The periodic check found b, completed later, and c, whose event was lost.
