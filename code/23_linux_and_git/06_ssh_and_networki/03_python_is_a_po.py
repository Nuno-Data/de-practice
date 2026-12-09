# SSH and Networking Commands: Python: is a port open

import socket

server = socket.socket()
server.bind(("127.0.0.1", 0))
server.listen()
port = server.getsockname()[1]

def is_open(host, port, timeout=1.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

print(is_open("127.0.0.1", port))
server.close()
print(is_open("127.0.0.1", port))

# Output: True / False. Like nc -zv: the port answers while the server listens, and refuses after it closes.
