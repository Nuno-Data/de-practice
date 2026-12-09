# Entra ID and Managed Identities: A token is for one audience

token = {"aud": "https://storage.azure.com", "oid": "id-1"}
for service in ("https://storage.azure.com", "https://vault.azure.net"):
    print(service, token["aud"] == service)

# Output: https://storage.azure.com True, https://vault.azure.net False
