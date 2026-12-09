# Testing and Deploying DAGs: A policy test for every DAG

dags = {
    "sales": {"catchup": False, "tasks": {
        "load": {"timeout": 60, "retries": 2, "up": []},
        "check": {"timeout": 10, "retries": 0, "up": ["load"]},
        "publish": {"timeout": 10, "retries": 1, "up": ["check"]}}},
}

def upstream(tasks, name):
    direct = set(tasks[name]["up"])
    return direct | {x for u in direct for x in upstream(tasks, u)}

def test_every_task_has_a_timeout():
    assert all(t["timeout"] for d in dags.values() for t in d["tasks"].values())

def test_publish_waits_for_the_check():
    assert all("check" in upstream(d["tasks"], "publish") for d in dags.values())

def test_catchup_is_explicit():
    assert all(isinstance(d.get("catchup"), bool) for d in dags.values())

# Result: 3 passed. The same rules apply to every DAG that someone adds later.
