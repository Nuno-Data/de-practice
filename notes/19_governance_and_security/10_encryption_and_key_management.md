# Encryption and Key Management

## Summary

Encryption protects data **in transit and at rest**. Key management decides who controls keys, how they rotate and how access is audited. Encryption only helps if keys are better protected than data.

## Key Concepts

| Concept | Meaning |
|---|---|
| In transit | TLS between clients and services |
| At rest | Disk, object or database encryption |
| Envelope encryption | Data key encrypts data, master key encrypts data key |
| Provider-managed key | Cloud manages everything |
| Customer-managed key | You control policy, rotation, disabling |
| Customer-supplied or external key | Key held outside the provider |
| Client-side encryption | Data encrypted before it is sent |

- Rotation creates new key versions. Old versions still decrypt old data
- Disabling or deleting a key makes its data unreadable

## Deep Dive

**What encryption protects against**

At rest: someone obtaining the disks, backups or storage objects without going through the service. In transit: someone reading network traffic. It does not protect against authorized users, compromised application credentials, or SQL access, because the service decrypts transparently for them. In interviews, saying this clearly separates you from people who think "encrypted" means "safe".

**Envelope encryption step by step**

The service asks the key service for a data key. It receives the key in plaintext and also wrapped (encrypted) with the master key. It encrypts data with the plaintext data key (AES-256-GCM), stores the wrapped key next to the data, and forgets the plaintext key. To read, it sends the wrapped key to the key service, which checks permission, unwraps it and returns the plaintext. Benefits: large data never travels to the key service, every decryption is authorized and logged, and the master key never leaves the hardware security module.

**Key ownership options**

Provider-managed keys: default, no effort, no control or separate audit. Customer-managed keys in the provider's key service: you control key policy, rotation, disabling, and see usage in audit logs, at extra cost and with responsibility. External keys held outside the cloud (AWS external key store, Google Cloud External Key Manager, Azure managed HSM options): for regulations requiring control outside the provider, with availability risk because the cloud depends on your key system. Client-side encryption: the provider never sees plaintext, but its engines cannot query the data either.

**Rotation**

Automatic rotation creates a new key version for new encryption. Old data stays encrypted with old versions, which remain available for decryption. So rotation does not re-encrypt existing data and does not help after a key compromise unless data is re-encrypted. Know this nuance.

**Dangers**

Disabling or scheduling deletion of a key makes all data under it unreadable, including backups. Key services have waiting periods for deletion (for example 7 to 30 days in AWS KMS) to allow recovery. Alert on disable and delete events. Separate duties: key administrators should not be data readers, and data admins should not manage keys.

**Key per what?**

One key per environment and data domain is common. Per tenant keys allow revoking one customer's data, useful in multi-tenant SaaS. Per person keys allow crypto-shredding for erasure. More keys mean more cost and management, so choose by the revocation unit you need.

**In transit details**

TLS 1.2 or newer everywhere, including inside the network: private networks are not a reason to skip TLS. Verify certificates in clients instead of disabling verification to fix an error. Mutual TLS for service-to-service in sensitive systems.

**Field-level encryption**

Encrypt specific columns in the application or pipeline, so even database admins see ciphertext. Deterministic encryption allows equality lookups, randomized does not. Querying encrypted columns is limited, so use it for the few fields that need it.

**Never invent cryptography**

Use the platform's key service and well-known libraries. Hand-written ciphers, reused nonces with AES-GCM, or keys in code are classic failures.

**Rotation does not re-encrypt old data**

```python
data = [{"file": "jan.parquet", "key_version": 1}, {"file": "feb.parquet", "key_version": 1}]
current = 2
data.append({"file": "mar.parquet", "key_version": current})
compromised = 1
print([d["file"] for d in data if d["key_version"] == compromised])
```

**Output:** ['jan.parquet', 'feb.parquet']. After a compromise these files must be re-encrypted, rotation alone does not fix them.

**Why only a small key travels**

```python
data_gb, wrapped_key_bytes = 500, 184
print(data_gb * 1024 ** 3 // wrapped_key_bytes, "times smaller than sending the data")
```

**Output:** 2917776695 times smaller than sending the data. The key service only sees the small wrapped key (illustrative size).

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Key service | KMS | Cloud KMS |
| Hardware keys | CloudHSM, KMS HSM | Cloud HSM |
| External keys | KMS external key store | Cloud External Key Manager |

## Examples

**Python: envelope encryption idea**

```python
import os, hashlib

def xor(data, key):
    stream = hashlib.sha256(key).digest() * (len(data) // 32 + 1)
    return bytes(a ^ b for a, b in zip(data, stream))

master, data_key = os.urandom(32), os.urandom(32)
ciphertext = xor(b"card=4111", data_key)
wrapped_key = xor(data_key, master)
print(xor(ciphertext, xor(wrapped_key, master)))
```

**Output:** b'card=4111'. Toy cipher to show the steps only. Real systems use AES-GCM through a key service.

**Python: what rotation means**

```python
versions = {1: "key-v1", 2: "key-v2"}
files = [("2025.parquet", 1), ("2026.parquet", 2)]
primary = max(versions)
print([(name, versions[v]) for name, v in files], "new writes use", versions[primary])
```

**Output:** both files stay readable with their own version, and new writes use key-v2

**AWS CLI: encrypt a small value with KMS**

```text
aws kms encrypt --key-id alias/data-key --plaintext fileb://value.txt --query CiphertextBlob --output text
```

## Common Pitfalls

- Assuming encryption at rest protects from users with access
- Deleting a key that still protects backups
- Keys and data controlled by the same broad role
- Rolling your own cryptography

## Interview Questions

**1. What is envelope encryption?**

Data is encrypted with a data key, and the data key is encrypted with a master key in a key service.

**2. Does encryption at rest stop an analyst with SELECT?**

No. It protects against stolen disks or storage access, not authorized queries.

**3. Why use customer-managed keys?**

Control of policy, rotation, audit and the ability to revoke access to data.

## Interview Answers in Depth

**Our data is encrypted at rest. Is it secure?**

**Strong answer:** Encryption at rest protects against storage-level theft. Security also needs access control, least privilege, network controls, monitoring, and key management with separated duties. An authorized but malicious query is not stopped by encryption.

**Follow-up: what adds protection against admins?** Customer-managed keys with separate key admins, or field-level and client-side encryption for the most sensitive fields.

**What happens if someone deletes the KMS key?**

**Strong answer:** After the waiting period all data encrypted under it, including backups, becomes unreadable. Prevent with permissions, alerts on schedule-deletion events and multi-person approval.

**Trap:** treating key deletion as a safe cleanup.

**Explain envelope encryption.**

**Strong answer:** A data key encrypts the data, the master key in a key service encrypts the data key, and the wrapped key is stored with the data. Decryption requires an authorized call to unwrap the key.

## Links

- Secrets Management
- IAM and Service Accounts
