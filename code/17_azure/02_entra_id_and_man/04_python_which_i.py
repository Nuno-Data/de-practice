# Entra ID and Managed Identities: Python: which identity type

def choose(consumers, outside_azure):
    if outside_azure:
        return "workload identity federation"
    return "user-assigned" if consumers > 1 else "system-assigned"

print(choose(1, False), choose(5, False), choose(1, True), sep=" | ")

# Output: system-assigned | user-assigned | workload identity federation
