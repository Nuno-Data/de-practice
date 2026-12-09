# Data Types and Data Structures: Use a queue

from collections import deque

queue = deque(["first", "second"])
queue.append("third")
print(queue.popleft(), list(queue))

# Output: first ['second', 'third']
