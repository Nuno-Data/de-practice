# DynamoDB: Python: detect a hot key

from collections import Counter

requests = ["A"] * 80 + ["B"] * 10 + ["C"] * 10
key, count = Counter(requests).most_common(1)[0]
print(key, count / len(requests))

# Output: A 0.8
