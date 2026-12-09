# GitLab CI, Azure DevOps and Cloud Build: Mapping concepts across tools

concepts = {
    "ordering": {"github": "needs", "gitlab": "needs / stages", "azure": "dependsOn", "cloudbuild": "waitFor"},
    "condition": {"github": "if", "gitlab": "rules", "azure": "condition", "cloudbuild": "trigger filters"},
    "approval": {"github": "environment reviewers", "gitlab": "protected environment", "azure": "environment checks", "cloudbuild": "Cloud Deploy approval"},
}
print(concepts["ordering"]["azure"], "|", concepts["approval"]["cloudbuild"])

# Output: dependsOn | Cloud Deploy approval
