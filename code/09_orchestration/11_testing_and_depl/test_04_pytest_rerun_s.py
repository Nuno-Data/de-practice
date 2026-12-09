# Testing and Deploying DAGs: Pytest: rerun safely

def load(target, rows):
    target.update({row["id"]: row for row in rows})

def test_rerun():
    target, rows = {}, [{"id": 1, "total": 20}]
    load(target, rows)
    load(target, rows)
    assert target == {1: {"id": 1, "total": 20}}

# Result: 1 passed
