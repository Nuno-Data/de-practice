# Snowflake Essentials: Python: estimate warehouse credits

credits_per_hour = {"XSMALL": 1, "SMALL": 2, "MEDIUM": 4}
print(credits_per_hour["SMALL"] * 30 / 60)

# Output: 1.0 credit for 30 minutes in this simplified example. Check current billing rules.
