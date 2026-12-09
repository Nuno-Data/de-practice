# Environments: Dev, Test, Prod: Python: guard against running in the wrong environment

def drop_table(env, confirm=False):
    if env == "prod" and not confirm:
        return "refused: production needs explicit confirmation"
    return f"dropped in {env}"

print(drop_table("dev"), "|", drop_table("prod"))

# Output: dropped in dev | refused: production needs explicit confirmation
