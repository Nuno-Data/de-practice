# Snowflake Essentials: Cost of a suspend policy

def billed_seconds(every_s, query_s, suspend_s):
    active = max(60, query_s + suspend_s)
    return 3600 if active >= every_s else 3600 // every_s * active

print(billed_seconds(120, 3, 60), billed_seconds(600, 3, 60), billed_seconds(600, 3, 600))

# Output: 1890 378 3600. Seconds billed per hour in a simplified model.
