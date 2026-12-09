# Windowing: Tumbling, Sliding, Session: Python: tumbling windows

from collections import Counter

events = [1, 4, 5, 9, 10]
print(sorted(Counter(event // 5 * 5 for event in events).items()))

# Output: [(0, 2), (5, 2), (10, 1)]
