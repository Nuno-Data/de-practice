# Volumes and Networking: Resolving a service name on a network

networks = {"etl": {"postgres": "172.20.0.2", "kafka": "172.20.0.3", "job": "172.20.0.4"}, "bridge": {"legacy": "172.17.0.2"}}

def resolve(from_net, name):
    return networks[from_net].get(name, "NXDOMAIN")

print(resolve("etl", "postgres"), resolve("etl", "legacy"))

# Output: 172.20.0.2 NXDOMAIN. Names resolve only for containers on the same user-defined network.
