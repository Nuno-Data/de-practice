# Writing Airflow DAGs: A factory that stays deterministic

import json

config = json.loads('[{"name": "orders", "key": "id"}, {"name": "customers", "key": "id"}]')

def build(config):
    tasks, edges = [], []
    for c in sorted(config, key=lambda c: c["name"]):
        steps = [f"{step}_{c['name']}" for step in ("extract", "test", "publish")]
        tasks += steps
        edges += list(zip(steps, steps[1:]))
    return tasks, edges

print(build(config) == build(list(reversed(config))))
print(build(config)[0][:3])

# Output: True, then ['extract_customers', 'test_customers', 'publish_customers']
