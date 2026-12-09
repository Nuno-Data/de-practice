# S3: Cost of transitions for tiny objects

def saving(objects, kb, std=0.023, ia=0.0125, transition_per_1000=0.01, min_kb=128):
    gb_std = objects * kb / 1e6
    gb_ia = objects * max(kb, min_kb) / 1e6
    return round(gb_std * std - gb_ia * ia), round(objects / 1000 * transition_per_1000)

print(saving(100_000_000, 10), saving(100_000, 10_000))

# Output: (-137, 1000) (10, 1). Monthly saving and one-time transition cost, illustrative: tiny objects lose money, large objects with the same total size save.
