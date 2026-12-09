# Compression and Serialization: Python: measure compression

import bz2, gzip, zlib

data = b"2026-01-01,completed,EUR\n" * 1000
print("original", len(data))
for name, codec in [("gzip", gzip), ("bzip2", bz2), ("zlib", zlib)]:
    packed = codec.compress(data)
    assert codec.decompress(packed) == data
    print(name, len(packed) < len(data))

# Output: original 25000, then True for each codec
