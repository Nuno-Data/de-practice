# Project Setup and Profiles: How the default schema name is built

def default_schema(target_schema, custom=None):
    return target_schema if custom is None else f"{target_schema}_{custom}"

def prod_rule(target, target_schema, custom=None):
    return custom if target == "prod" and custom else default_schema(target_schema, custom)

print(default_schema("dbt_ana", "marts"), prod_rule("prod", "analytics", "marts"), prod_rule("dev", "dbt_ana", "marts"))

# Output: dbt_ana_marts marts dbt_ana_marts
