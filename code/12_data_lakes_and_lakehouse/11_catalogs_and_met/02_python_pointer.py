# Catalogs and Metastores: Python: pointer update with compare and swap (simulation)

catalog = {"sales.orders": "metadata-v1"}

def commit(table, expected, new):
    if catalog[table] != expected:
        return False
    catalog[table] = new
    return True

print(commit("sales.orders", "metadata-v1", "metadata-v2"), commit("sales.orders", "metadata-v1", "metadata-v3"))

# Output: True False
