# Bigtable and Firestore: Python: document update with a version (simulation)

document = {"stock": 10, "version": 1}

def update(expected, stock):
    if document["version"] != expected:
        return False
    document.update(stock=stock, version=expected + 1)
    return True

print(update(1, 9), update(1, 8), document)

# Output: True False {'stock': 9, 'version': 2}
