# MWAA and Step Functions: Transitions cost

items, per_item, runs_day, price_per_million = 1000, 5, 1440, 25
transitions = items * per_item * runs_day
batched = (items // 100) * per_item * runs_day
print(transitions, transitions / 1e6 * price_per_million, round(batched / 1e6 * price_per_million, 2))

# Output: 7200000 180.0 1.8. Per day, illustrative, and with 100 items in each batch.
