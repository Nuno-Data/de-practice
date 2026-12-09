# Performance and Memory Profiling: Accidental quadratic

def copies(chunks, rows):
    growing = sum(i * rows for i in range(1, chunks + 1))
    once = chunks * rows
    return growing // once

print(copies(1000, 100))
print(round(1_000_000 * 0.001 / 60, 1), 1_000_000 // 1000 * 0.005)

# Output: 500 times more copying when growing in a loop, then 16.7 minutes of single inserts against 5.0 seconds in batches
