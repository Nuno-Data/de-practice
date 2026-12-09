# Workspaces and Environments: Choosing state keys per environment and component

def key(env, component):
    assert env in {"dev", "test", "prod"}, "unknown environment"
    return f"{component}/{env}/terraform.tfstate"

print([key(e, "data-platform") for e in ("dev", "prod")])

# Output: ['data-platform/dev/terraform.tfstate', 'data-platform/prod/terraform.tfstate']. Separate keys, and in practice separate buckets or accounts for prod.
