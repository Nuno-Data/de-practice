# Photon and Query Optimization: Python: compare a controlled change

before = {"seconds": 40, "bytes": 1000, "rows": 50}
after = {"seconds": 25, "bytes": 400, "rows": 50}
print(before["rows"] == after["rows"], round(before["seconds"] / after["seconds"], 2))

# Output: True 1.6
