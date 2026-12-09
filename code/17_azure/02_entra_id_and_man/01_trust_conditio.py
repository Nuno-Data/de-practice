# Entra ID and Managed Identities: Trust conditions of a federated credential

trusted = {"issuer": "https://token.actions.githubusercontent.com", "subject": "repo:acme/lake:environment:prod", "audience": "api://AzureADTokenExchange"}

def accepted(token):
    return all(token.get(k) == v for k, v in trusted.items())

good = dict(trusted)
other = {**trusted, "subject": "repo:acme/lake:pull_request"}
print(accepted(good), accepted(other))

# Output: True False. Signature and expiry are checked too in reality.
