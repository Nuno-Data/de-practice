# Environments: Dev, Test, Prod: Python: configuration per environment

base = {"warehouse": "wh", "threads": 4, "alerts": False}
overrides = {"prod": {"threads": 16, "alerts": True}, "dev": {"threads": 2}}

def config(env):
    return {**base, **overrides.get(env, {}), "schema": f"analytics_{env}"}

print(config("dev"), config("prod"), sep="\n")

# Output: dev has 2 threads, no alerts, schema analytics_dev. prod has 16 threads, alerts on, schema analytics_prod.
