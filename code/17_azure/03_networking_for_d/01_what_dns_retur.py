# Networking for Data Engineers: What DNS returns decides the path

import ipaddress

def path(resolved_ip, public_access):
    if ipaddress.ip_address(resolved_ip).is_private:
        return "private endpoint"
    return "public" if public_access else "refused"

print(path("10.0.4.5", False), path("20.60.1.1", False), sep=" | ")

# Output: private endpoint | refused. The second job has no link to the private DNS zone.
