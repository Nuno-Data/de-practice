# Pull Requests and Code Review: CODEOWNERS routing

from fnmatch import fnmatch

owners = [("*", "@data-team"), ("models/finance/*", "@finance-analytics"), ("terraform/*", "@platform")]
def reviewers(path):
    match = [o for pattern, o in owners if fnmatch(path, pattern)]
    return match[-1]

print(reviewers("models/finance/fct_revenue.sql"), reviewers("terraform/iam.tf"), reviewers("README.md"))

# Output: @finance-analytics @platform @data-team. Like GitHub, the last matching pattern wins.
