# SSH and Networking Commands: Refused versus timeout

import socket

s = socket.socket()
s.bind(("127.0.0.1", 0))
port = s.getsockname()[1]
s.close()

try:
    socket.create_connection(("127.0.0.1", port), timeout=5)
except ConnectionRefusedError:
    print("refused: host reachable, nothing listening")
except socket.timeout:
    print("timeout: likely firewall or routing")

# Output: refused: host reachable, nothing listening. A refusal points to the service, a timeout to the network path.
