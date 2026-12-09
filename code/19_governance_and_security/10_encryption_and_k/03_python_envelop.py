# Encryption and Key Management: Python: envelope encryption idea

import os, hashlib

def xor(data, key):
    stream = hashlib.sha256(key).digest() * (len(data) // 32 + 1)
    return bytes(a ^ b for a, b in zip(data, stream))

master, data_key = os.urandom(32), os.urandom(32)
ciphertext = xor(b"card=4111", data_key)
wrapped_key = xor(data_key, master)
print(xor(ciphertext, xor(wrapped_key, master)))

# Output: b'card=4111'. Toy cipher to show the steps only. Real systems use AES-GCM through a key service.
