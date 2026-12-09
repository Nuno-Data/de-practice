# Performance Tuning Method: Python: Amdahl's law

def overall_speedup(part_share, part_speedup):
    return 1 / ((1 - part_share) + part_share / part_speedup)

print(round(overall_speedup(0.1, 10), 2), round(overall_speedup(0.7, 2), 2))

# Output: 1.1 1.54. Making a 10 percent step ten times faster gives only 1.1 times overall; halving a 70 percent step gives 1.54 times.
