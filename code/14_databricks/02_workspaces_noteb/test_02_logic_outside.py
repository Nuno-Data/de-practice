# Workspaces, Notebooks and Git Folders: Logic outside the notebook, with a test

def latest_per_key(rows):
    best = {}
    for key, version, value in rows:
        if key not in best or version > best[key][0]:
            best[key] = (version, value)
    return {k: v for k, (_, v) in best.items()}

def test_empty():
    assert latest_per_key([]) == {}

def test_out_of_order():
    assert latest_per_key([("a", 2, "new"), ("a", 1, "old")]) == {"a": "new"}

# Result: 2 passed
