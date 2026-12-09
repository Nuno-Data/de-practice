# Kubernetes Architecture: Scheduling: filter then score

nodes = {"n1": {"cpu": 2000, "mem": 4096, "taint": None}, "n2": {"cpu": 6000, "mem": 16384, "taint": None}, "n3": {"cpu": 8000, "mem": 32768, "taint": "gpu"}}
pod = {"cpu": 1500, "mem": 6144, "tolerates": None}
fits = {n: v for n, v in nodes.items() if v["cpu"] >= pod["cpu"] and v["mem"] >= pod["mem"] and v["taint"] in (None, pod["tolerates"])}
best = max(fits, key=lambda n: (fits[n]["cpu"] - pod["cpu"]) + (fits[n]["mem"] - pod["mem"]) / 4)
print(sorted(fits), best)

# Output: ['n2'] n2. n1 lacks memory, n3 has a taint the pod does not tolerate.
