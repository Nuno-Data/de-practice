# Caching and Persistence: Is the bet worth it?

def worth_it(compute, write_cache, read_cache, uses):
    return compute * uses, compute + write_cache + read_cache * (uses - 1)

print(worth_it(100, 30, 10, 1), worth_it(100, 30, 10, 3))

# Output: with one use the cache loses, 130 against 100. With three it wins, 150 against 300.
