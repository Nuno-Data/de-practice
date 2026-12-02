# Networking for Data Engineers: Python: security group idea

inbound = {("app-sg", 5432)}

def permitted(source, port):
    return (source, port) in inbound

print(permitted("app-sg", 5432), permitted("internet", 5432))

# Output: True False
