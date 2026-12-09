# Snowflake Essentials: Storage of a table rewritten every day

def stored_tb(table_tb, time_travel_days, fail_safe_days):
    return table_tb * (1 + time_travel_days + fail_safe_days)

print(stored_tb(1, 1, 7), stored_tb(1, 0, 0), stored_tb(1, 90, 7))

# Output: 9 1 98. Permanent by default, transient with no Time Travel, and permanent with 90 days.
