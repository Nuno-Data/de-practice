# DynamoDB: Python: conditional write (simulation)

item = {"stock": 10, "version": 1}

def update(expected, stock):
    if item["version"] != expected:
        return False
    item.update(stock=stock, version=expected + 1)
    return True

print(update(1, 9), update(1, 8), item)

# Output: True False {'stock': 9, 'version': 2}
