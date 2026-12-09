# Networking for Data Engineers: Python: NSG rules by priority (simulation)

rules = [(200, "allow", 5432), (100, "deny", 5432), (300, "allow", 443)]

def decide(port):
    for priority, action, rule_port in sorted(rules):
        if rule_port == port:
            return action
    return "default rules"

print(decide(5432), decide(443))

# Output: deny allow. The lowest number is checked first.
