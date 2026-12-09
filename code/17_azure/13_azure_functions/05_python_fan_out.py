# Azure Functions and Logic Apps: Python: fan out, fan in

from concurrent.futures import ThreadPoolExecutor

def count_rows(file):
    return {"a": 10, "b": 20, "c": 30}[file]

with ThreadPoolExecutor(max_workers=3) as pool:
    print(sum(pool.map(count_rows, ["a", "b", "c"])))

# Output: 60
