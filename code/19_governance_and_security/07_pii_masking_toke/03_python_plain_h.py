# PII: Masking, Tokenization, Anonymization: Python: plain hash or keyed hash

import hashlib, hmac

email = "ana@example.com"
plain = hashlib.sha256(email.encode()).hexdigest()[:12]
guesses = {hashlib.sha256(g.encode()).hexdigest()[:12]: g for g in ["rui@example.com", "ana@example.com"]}
keyed = hmac.new(b"secret-from-vault", email.encode(), hashlib.sha256).hexdigest()[:12]
print(guesses.get(plain), keyed in guesses)

# Output: ana@example.com False. A guessed list reverses a plain hash, a keyed hash resists it.
