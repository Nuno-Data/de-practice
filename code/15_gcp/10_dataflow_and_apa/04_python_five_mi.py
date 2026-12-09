# Dataflow and Apache Beam: Python: five-minute windows

from collections import Counter

events = [0, 120, 299, 300, 420]
print(Counter(second // 300 * 300 for second in events))

# Output: 3 events in window 0 and 2 in window 300
