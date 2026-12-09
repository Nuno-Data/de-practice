# Decorators and Context Managers: Cache a pure lookup

from functools import lru_cache

@lru_cache(maxsize=128)
def normalize(value):
    return value.strip().lower()

normalize(" Porto ")
normalize(" Porto ")
print(normalize.cache_info().hits)

# Output: 1
