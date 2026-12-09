# Asset Bundles and CI-CD: Expand and contract keeps rollback possible

def old_code(row):
    return row["amount"]

def new_code(row):
    return row["amount_eur"]

expanded, contracted = {"amount": 10, "amount_eur": 10}, {"amount_eur": 10}
for row in (expanded, contracted):
    try:
        print(new_code(row), old_code(row))
    except KeyError as e:
        print("old code fails:", e)

# Output: 10 10, then old code fails: 'amount'. Remove the old column only when rollback to old code is no longer needed.
