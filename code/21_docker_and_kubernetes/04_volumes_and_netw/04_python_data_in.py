# Volumes and Networking: Python: data in the writable layer is lost

container = {"writable_layer": ["/tmp/out.csv"], "volume": ["/data/out.parquet"]}
after_removal = {"volume": container["volume"]}
print(after_removal)

# Output: {'volume': ['/data/out.parquet']}. Only volume data survives removing the container.
