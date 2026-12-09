# Environments: Dev, Test, Prod: Personal schemas and CI schemas

def target_schema(env, user=None, pr=None):
    if env == "dev":
        return f"dbt_{user}"
    if env == "ci":
        return f"ci_pr_{pr}"
    return "analytics"

print(target_schema("dev", user="ana"), target_schema("ci", pr=412), target_schema("prod"))

# Output: dbt_ana ci_pr_412 analytics
