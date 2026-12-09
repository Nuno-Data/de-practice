# Cheat Sheets: Python: measure instead of guessing

import timeit

setup = "from collections import deque; l = list(range(20000)); d = deque(l)"
t_list = min(timeit.repeat("l.insert(0, 1); l.pop(0)", setup=setup, number=2000, repeat=3))
t_deque = min(timeit.repeat("d.appendleft(1); d.popleft()", setup=setup, number=2000, repeat=3))
print(t_list > 10 * t_deque)

# Output: True. Inserting at the front of a list moves every element; a deque does it in constant time.
