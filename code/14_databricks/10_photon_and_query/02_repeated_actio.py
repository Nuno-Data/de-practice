# Photon and Query Optimization: Repeated actions read again

reads = 0

def source():
    global reads
    reads += 1
    return [1, 2, 3, 4]

for _ in range(3):
    sum(1 for x in source() if x > 1)
lazily = reads
cached = source()
for _ in range(3):
    sum(1 for x in cached if x > 1)
print(lazily, reads - lazily)

# Output: 3 1
