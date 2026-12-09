# Pull Requests and Code Review

## Summary

A pull request (merge request in GitLab) proposes merging a branch, **runs automated checks, and invites review** before code reaches main. Good reviews catch bugs, share knowledge and keep standards; good pull requests are small, explained and easy to review.

## Key Concepts

| Element | Purpose |
|---|---|
| Description | What, why, how it was tested, risks, screenshots or data diffs |
| CI checks | Tests, lint, plans, data tests must pass |
| Reviewers | Code owners and teammates |
| Branch protection | No direct pushes to main, required checks and approvals |
| Merge method | Merge commit, squash or rebase |
| Draft pull request | Early feedback before it is ready |

**What reviewers look for in data code**

- Correctness: joins, grain, null handling, time zones, idempotency
- Data impact: row counts, changed numbers, backfill needs
- Performance and cost: full scans, partitions, cluster sizes
- Security: secrets, PII, permissions
- Tests, documentation and naming

**Good habits**

- Under about 400 changed lines where possible
- Review within hours, not days
- Comment on code, not people, and separate blocking from optional comments

## Deep Dive

**Why code review matters**

Review catches defects, but research and experience show its bigger benefits are knowledge sharing, consistency, and better design through discussion. For data work, review is also where business logic gets a second pair of eyes: a wrong join or filter produces plausible but wrong numbers that no test notices. Good review culture is a strong signal of a healthy team, and interviewers ask about it to judge collaboration.

**Writing a pull request that gets reviewed well**

Keep it small and focused on one change. Title says what changes; description says why, how it was tested, what data changes (row counts, a data diff, sample outputs), whether a backfill is needed, and the risks and rollback. Link the ticket. Point reviewers to the important parts. Self-review the diff before requesting review; you will find half the issues yourself. Mark drafts for early design feedback.

**Reviewing data code**

For SQL and models: does the grain stay as intended (duplicates after joins), are join keys and types correct, how are nulls and late data handled, are time zones and date boundaries right, are filters complete, is the logic idempotent and incremental-safe, does it scan whole tables unnecessarily, are tests and documentation updated. For pipelines: retries, error handling, secrets, logging, and configuration. For infrastructure: the plan, especially replacements and IAM.

**Comment style**

Explain reasons, ask questions when unsure, and label comments: blocking, suggestion, nit, question. Praise good solutions. Separate style (which automation should handle) from substance. Authors should respond to every comment, and either change the code or explain. Disagreements that go back and forth more than twice move to a call.

**Speed and flow**

Long review waits are a major source of lead time. Teams agree on response times (for example within half a working day), keep pull requests small, and use pairing for complex changes. Stacked pull requests split large features into dependent small ones. Merge queues keep main green when many pull requests merge.

**Automation around review**

CODEOWNERS assigns reviewers by path. Required checks: tests, lint, slim CI builds, Terraform plans, security scans. Bots post data diffs, plan summaries and cost estimates. AI review assistants can catch common issues and summarize changes, but they do not replace a human who understands the business context; treat their comments like any other reviewer's, with judgment.

**Approvals and responsibility**

An approval means the reviewer understands and agrees, not that they ran everything. The author remains responsible for testing and for watching the deployment. Two approvals for risky areas (IAM, production data deletion), one for normal changes is common.

**Review as learning**

Juniors learn the codebase and standards through review; seniors learn new ideas. Rotating reviewers spreads knowledge and reduces the bus factor.

**CODEOWNERS routing**

```python
from fnmatch import fnmatch

owners = [("*", "@data-team"), ("models/finance/*", "@finance-analytics"), ("terraform/*", "@platform")]
def reviewers(path):
    match = [o for pattern, o in owners if fnmatch(path, pattern)]
    return match[-1]

print(reviewers("models/finance/fct_revenue.sql"), reviewers("terraform/iam.tf"), reviewers("README.md"))
```

**Output:** @finance-analytics @platform @data-team. Like GitHub, the last matching pattern wins.

**A data diff for reviewers**

```sql
CREATE TABLE prod AS SELECT * FROM (VALUES (1, 100.0), (2, 50.0), (3, 75.0)) AS t(order_id, revenue);
CREATE TABLE pr AS SELECT * FROM (VALUES (1, 100.0), (2, 45.0), (4, 20.0)) AS t(order_id, revenue);
SELECT COALESCE(p.order_id, r.order_id) AS order_id, CASE WHEN r.order_id IS NULL THEN 'removed' WHEN p.order_id IS NULL THEN 'added' ELSE 'changed' END AS change FROM prod p FULL JOIN pr r USING (order_id) WHERE p.revenue IS DISTINCT FROM r.revenue ORDER BY order_id;
```

**Result:** 2 changed, 3 removed, 4 added. Reviewers see exactly which rows the change affects, not only the SQL.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Pull request checks | CodeBuild reports to GitHub or GitLab | Cloud Build status checks |
| AI-assisted review | Amazon Q Developer | Gemini Code Assist |

## Examples

**Pull request template (not run here)**

```text
## What and why
## How it was tested
- [ ] Unit tests
- [ ] dbt build on the pull request schema
- [ ] Data diff reviewed
## Data impact and backfill
## Risks and rollback
```

**Python: is this pull request too large**

```python
files = {"models/fct_orders.sql": (120, 30), "models/schema.yml": (40, 5), "tests/test_orders.py": (80, 0), "seeds/countries.csv": (900, 0)}
code_lines = sum(a + d for f, (a, d) in files.items() if not f.startswith("seeds/"))
print(code_lines, "lines: ok to review" if code_lines <= 400 else "lines: split it")
```

**Output:** 275 lines: ok to review. Generated or seed files are reviewed differently from logic.

**SQL: review time by pull request size**

```sql
CREATE TABLE prs AS SELECT * FROM (VALUES (1, 80, 3), (2, 150, 5), (3, 600, 30), (4, 1200, 72), (5, 50, 2)) AS t(id, lines, hours_to_merge);
SELECT CASE WHEN lines <= 400 THEN 'small' ELSE 'large' END AS size, round(AVG(hours_to_merge), 1) AS avg_hours FROM prs GROUP BY size ORDER BY size;
```

**Result:** large 51.0, small 3.3. Illustrative numbers in a common pattern: large pull requests wait much longer.

## Common Pitfalls

- Pull requests with thousands of lines and no description
- Approving without reading because CI is green
- Reviews that only discuss style that a formatter should handle
- Leaving pull requests open for a week

## Interview Questions

**1. What makes a good pull request?**

Small, focused, clear description of what and why, tests and data impact shown, checks green.

**2. What do you check when reviewing SQL changes?**

Grain and joins, filters, nulls, performance, tests, and the effect on existing numbers.

**3. Squash merge or merge commit?**

Squash keeps main history one commit per change; merge commits keep detailed history. Teams pick one and stay consistent.

## Interview Answers in Depth

**How do you review a colleague's SQL model change?**

**Strong answer:** Read the description and data diff first, then check grain and joins for duplication, filters, null and time zone handling, incremental logic, performance, tests and documentation. I ask questions where intent is unclear, mark blocking issues clearly, and respond quickly.

**Follow-up: what if you disagree with the approach?** Discuss reasons and trade-offs early, ideally on a call, and escalate design questions to the team rather than blocking silently.

**How do you get your pull requests merged faster?**

**Strong answer:** Small, focused changes, a clear description with test evidence and data impact, self-review, green CI, and asking specific reviewers.

**What should automation handle instead of reviewers?**

**Strong answer:** Formatting, linting, tests, plans and diffs, so humans focus on logic and design.

**Trap:** approving because CI is green without reading the change.

## Links

- Testing and Linting in CI
- Deployment, CI and Slim CI
