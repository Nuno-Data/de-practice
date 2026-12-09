# Helm: Release history and rollback

history = [(1, "1.4.0", "superseded"), (2, "1.5.0", "superseded"), (3, "1.6.0", "failed")]
target = max(r for r, _, status in history if status == "superseded")
history.append((4, dict((r, v) for r, v, _ in history)[target], "deployed"))
print(history[-1])

# Output: (4, '1.5.0', 'deployed'). A rollback is a new revision with the old manifests, so history is never rewritten.
