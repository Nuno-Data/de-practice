# Docker Images and Layers: Ordering instructions for the cache

def rebuilt(order, changed):
    return order[order.index(changed):]

bad = ["FROM", "COPY . .", "RUN pip install -r requirements.txt", "CMD"]
good = ["FROM", "COPY requirements.txt .", "RUN pip install -r requirements.txt", "COPY . .", "CMD"]
print(len(rebuilt(bad, "COPY . .")), len(rebuilt(good, "COPY . .")))

# Output: 3 2. With the bad order a code change reruns pip install, with the good order only the code layer and CMD are rebuilt.
