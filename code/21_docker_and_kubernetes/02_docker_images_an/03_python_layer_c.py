# Docker Images and Layers: Python: layer cache invalidation

layers = ["FROM python:3.13-slim", "COPY requirements.txt", "RUN pip install", "COPY src/", "CMD"]
changed = "COPY src/"
first = layers.index(changed)
print("cached:", layers[:first])
print("rebuilt:", layers[first:])

# Output: cached: the first three layers, rebuilt: COPY src/ and CMD. Changing code does not reinstall dependencies.
