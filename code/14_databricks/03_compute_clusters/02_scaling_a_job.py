# Compute: Clusters, Pools, Serverless: Scaling a job that is not parallel

def minutes(serial, parallel, nodes):
    return round(serial + parallel / nodes, 1)

for n in (2, 4, 8):
    t = minutes(20, 40, n)
    print(n, t, round(n * t / 60, 2))

# Output: 2 40.0 1.33, then 4 30.0 2.0, then 8 25.0 3.33. Time falls little and node-hours rise, because 20 minutes are serial.
