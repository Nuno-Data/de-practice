# System Design Framework: Is this even a distributed problem

def size_class(gb_per_day):
    if gb_per_day < 50:
        return "single node or small warehouse"
    if gb_per_day < 5000:
        return "cloud warehouse or lakehouse"
    return "distributed processing and careful partitioning"

print([size_class(g) for g in (20, 800, 20000)])

# Output: ['single node or small warehouse', 'cloud warehouse or lakehouse', 'distributed processing and careful partitioning']. Rough thresholds; saying them out loud shows judgment.
