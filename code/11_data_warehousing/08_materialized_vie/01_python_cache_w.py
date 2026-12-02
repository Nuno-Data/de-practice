# Materialized Views and Caching: Python: cache with a data version

cache, calls = {}, 0

def revenue(city, version):
    global calls
    key = (city, version)
    if key not in cache:
        calls += 1
        cache[key] = 50 + version
    return cache[key]

print(revenue("Porto", 1), revenue("Porto", 1), revenue("Porto", 2), calls)

# Output: 51 51 52 2
