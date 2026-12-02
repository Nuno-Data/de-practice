# Managed Service for Apache Spark (formerly Dataproc): Python: preserve cluster independence

paths = {"input": "gs://bucket/raw/", "output": "gs://bucket/clean/"}
print(all(path.startswith("gs://") for path in paths.values()))

# Output: True
