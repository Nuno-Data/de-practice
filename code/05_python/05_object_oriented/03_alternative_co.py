# Object-Oriented Programming: Alternative constructor

class Connection:
    def __init__(self, host, port):
        self.host, self.port = host, port

    @classmethod
    def from_text(cls, text):
        host, port = text.rsplit(":", 1)
        return cls(host, int(port))

connection = Connection.from_text("localhost:5432")
print(connection.host, connection.port)

# Output: localhost 5432
