# Working with APIs: Call a local test API

import json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"items": [1, 2]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
try:
    with urlopen(f"http://127.0.0.1:{server.server_port}", timeout=5) as response:
        print(response.status, json.load(response)["items"])
finally:
    server.shutdown()
    server.server_close()

# Output: 200 [1, 2]
