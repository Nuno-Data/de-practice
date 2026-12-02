# Unity Catalog: Python: check fully qualified names

def valid(name):
    return len(name.split(".")) == 3 and all(name.split("."))

print(valid("main.sales.orders"), valid("sales.orders"))

# Output: True False
