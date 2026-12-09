# Docker Compose: Python: started is not ready

events = [(0, "postgres started"), (4, "postgres ready"), (1, "etl connects")]
ready_at = 4
print("fails" if 1 < ready_at else "works", "| with service_healthy etl waits until", ready_at)

# Output: fails | with service_healthy etl waits until 4
