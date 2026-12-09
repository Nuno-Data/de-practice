# Compression and Serialization: Python: run-length encoding

from itertools import groupby

values = ["PT", "PT", "PT", "ES", "ES"]
print([(value, len(list(group))) for value, group in groupby(values)])

# Output: [('PT', 3), ('ES', 2)]
