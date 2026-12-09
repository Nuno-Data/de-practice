# Pipeline Design Patterns: Python: fan out and combine

from concurrent.futures import ThreadPoolExecutor

def process(region):
    return {"region": region, "rows": {"north": 3, "south": 2}[region]}

with ThreadPoolExecutor(max_workers=2) as pool:
    results = list(pool.map(process, ["north", "south"]))
print(sum(result["rows"] for result in results))

# Output: 5
