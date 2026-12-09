# Governance: Microsoft Purview: Python: inventory before a migration

items = [("glossary term", True), ("lineage", False), ("owner", True), ("classification rule", True)]
print([name for name, exportable in items if not exportable])

# Output: ['lineage'], in an invented inventory
