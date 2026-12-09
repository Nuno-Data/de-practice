# EMR: Is Spot cheaper after interruptions?

def cost(price, hours, redo_share):
    return round(price * hours * (1 + redo_share), 2)

print(cost(1.00, 10, 0), cost(0.35, 10, 0.25), cost(0.35, 10, 2.0))

# Output: 10.0 4.38 10.5. Spot stays cheap until repeated work becomes very large.
