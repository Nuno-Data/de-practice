# Cloud SQL, AlloyDB and Spanner: Python: size a connection pool

database_limit, reserved, instances = 200, 40, 8
print((database_limit - reserved) // instances)

# Output: 20 connections per application instance
