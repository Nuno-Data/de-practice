# Testing and Deploying DAGs: Python: check a DAG definition policy

definitions = [
    {"dag_id": "sales", "owner": "data", "catchup": False, "retries": 2},
    {"dag_id": "bad", "owner": "", "catchup": None, "retries": 0},
]

def errors(item):
    return [name for name, valid in {
        "owner": bool(item["owner"]),
        "catchup": isinstance(item["catchup"], bool),
        "retries": item["retries"] >= 1,
    }.items() if not valid]

print({item["dag_id"]: errors(item) for item in definitions})

# Output: {'sales': [], 'bad': ['owner', 'catchup', 'retries']}
