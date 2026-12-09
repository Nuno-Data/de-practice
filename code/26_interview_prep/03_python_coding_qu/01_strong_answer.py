# Python Coding Questions: Strong answer: Normalize with a regular expression, then Counter; O(n) time.

import re
from collections import Counter

text = "The cat and the hat. THE end, and the cat!"
words = re.findall(r"[a-z']+", text.lower())
print(Counter(words).most_common(3))

# Output: [('the', 4), ('cat', 2), ('and', 2)]. most_common keeps first-seen order for equal counts; say so if ties matter.
