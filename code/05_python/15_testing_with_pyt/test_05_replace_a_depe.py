# Testing with pytest: Replace a dependency

class Client:
    def fetch(self):
        raise RuntimeError("network")

def count(client):
    return len(client.fetch())

def test_count(monkeypatch):
    client = Client()
    monkeypatch.setattr(client, "fetch", lambda: [1, 2])
    assert count(client) == 2

# Result: 1 passed
