# Volumes and Networking: Which address to use

def address(caller, target_container_port=5432, published=5433):
    return f"localhost:{published}" if caller == "host" else f"postgres:{target_container_port}"

print(address("host"), address("container"))

# Output: localhost:5433 postgres:5432. The host uses the published port, other containers use the service name and container port.
