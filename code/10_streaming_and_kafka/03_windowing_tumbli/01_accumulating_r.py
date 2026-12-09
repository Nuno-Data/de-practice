# Windowing: Tumbling, Sliding, Session: Accumulating results must not be summed

emitted = [5, 7]
sink = {}
for value in emitted:
    sink["10:00"] = value
print(sum(emitted), sink["10:00"])

# Output: 12 7
