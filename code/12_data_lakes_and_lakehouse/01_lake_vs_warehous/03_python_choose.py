# Lake vs Warehouse vs Lakehouse: Python: choose from needs

def choose(open_engines, managed_bi, unstructured):
    if unstructured and not managed_bi:
        return "lake"
    if open_engines:
        return "lakehouse"
    return "warehouse"

print(choose(False, True, False), choose(True, True, False), choose(False, False, True))

# Output: warehouse lakehouse lake. Use this as a discussion aid, not a universal rule.
