# Producers: A callback that is not ignored

class Producer:
    def __init__(self, fail):
        self.fail, self.sent = fail, []
    def send(self, key, callback):
        if key in self.fail:
            callback(key, RuntimeError("too large"))
        else:
            self.sent.append(key)
            callback(key, None)

failed = []
producer = Producer({"b"})
for key in "abc":
    producer.send(key, lambda k, e: failed.append((k, str(e))) if e else None)
print(producer.sent, failed, len(producer.sent) + len(failed) == 3)

# Output: ['a', 'c'] [('b', 'too large')] True
