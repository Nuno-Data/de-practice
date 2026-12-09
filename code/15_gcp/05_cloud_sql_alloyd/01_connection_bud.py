# Cloud SQL, AlloyDB and Spanner: Connection budget

def safe(instances, pool, reserved, maximum):
    used = instances * pool + reserved
    return used, used <= 0.8 * maximum, int((0.8 * maximum - reserved) // instances)

print(safe(200, 10, 20, 500), safe(40, 5, 20, 500))

# Output: (2020, False, 1) (220, True, 9). Used connections, whether safe, and the pool size that would fit.
