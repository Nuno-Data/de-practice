# Volumes and Networking: Python: port mapping

mappings = {"5433": "postgres:5432", "8080": "airflow:8080"}
host_port = "5433"
print(f"localhost:{host_port} -> {mappings[host_port]}")

# Output: localhost:5433 -> postgres:5432
