# Security and Cost Management: Python: least-privilege check

allowed = {"analyst": {"SELECT"}, "engineer": {"SELECT", "MODIFY"}}
requested = {"analyst": {"SELECT", "MODIFY"}, "engineer": {"SELECT"}}
print({role: sorted(requested[role] - allowed[role]) for role in requested})

# Output: {'analyst': ['MODIFY'], 'engineer': []}
