# Cloud Storage: A safe retry with a generation condition

obj = {"generation": 0, "data": None}

def write(data, if_generation):
    if obj["generation"] != if_generation:
        return 412
    obj.update(generation=obj["generation"] + 1, data=data)
    return 200

print(write("batch-7", 0), write("batch-7", 0), obj["data"])

# Output: 200 412 batch-7. The second attempt learns that the first succeeded.
