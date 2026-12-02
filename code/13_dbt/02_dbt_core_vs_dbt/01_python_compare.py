# dbt Core vs dbt Cloud: Python: compare operating effort

weights = {"low_operations": 5, "custom_control": 3}
choices = {"self-managed": {"low_operations": 2, "custom_control": 5}, "managed": {"low_operations": 5, "custom_control": 3}}
print({name: sum(weights[key] * values[key] for key in weights) for name, values in choices.items()})

# Output: {'self-managed': 25, 'managed': 34} with these example priorities
