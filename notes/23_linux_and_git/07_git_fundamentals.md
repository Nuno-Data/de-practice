# Git Fundamentals

## Summary

Git is a **distributed version control system**: every clone has the full history. Changes move from the working directory to the **staging area** (index) and into **commits**, which form a history you can share through remotes like GitHub or GitLab.

## Key Concepts

| Area | Meaning |
|---|---|
| Working directory | Files as you edit them |
| Staging area (index) | Changes selected for the next commit |
| Repository | Commits, branches and tags in .git |
| Remote | Another copy, usually origin on GitHub or GitLab |

**Commands**

| Command | Use |
|---|---|
| git init, git clone | Create or copy a repository |
| git status, git diff, git diff --staged | See changes |
| git add, git commit -m | Stage and record |
| git log --oneline --graph | History |
| git fetch, git pull, git push | Exchange with remotes |
| git restore, git switch | Undo file changes, change branches |

**Commits**

- A snapshot of the project with author, message and parent commits
- Identified by a hash of its content and history
- Small, focused commits with clear messages make history useful

**.gitignore**

- Exclude data files, virtual environments, secrets, .terraform, target folders

## Deep Dive

**Git's data model**

Git stores four kinds of objects, each addressed by a hash of its content: blobs (file contents), trees (directories listing blobs and trees with names and modes), commits (a tree, parent commits, author, committer, message) and annotated tags. A commit's hash depends on its tree and parents, so changing any old commit changes all later hashes, which is why history rewriting is visible and why commits are tamper-evident. Git is moving from SHA-1 to SHA-256 object formats, but most repositories still use SHA-1.

**References**

Branches are files containing a commit hash (refs/heads/main). HEAD points to the current branch, or directly to a commit when detached. Remote-tracking branches (origin/main) record where the remote's branches were at the last fetch. Tags name specific commits, typically releases. Understanding that branches are just movable pointers explains most Git behavior: creating branches is free, and "losing" a commit means only that no reference points to it.

**The three areas**

Working directory, index (staging area) and repository. git add copies file contents into the index; git commit turns the index into a tree and creates a commit. git diff compares working directory and index, git diff --staged compares index and last commit. git add -p stages parts of files, producing focused commits from mixed changes.

**Remotes and synchronization**

fetch downloads objects and updates remote-tracking branches without touching your work. pull runs fetch and then merge (or rebase with pull.rebase=true). push sends commits and moves the remote branch only if it is a fast-forward, unless forced. Clone creates origin and checks out the default branch. Many teams set pull to rebase to avoid needless merge commits on local updates.

**Writing good commits**

One logical change per commit. A subject line under about 50 characters in the imperative ("Add customer dimension"), a blank line, then a body explaining why. Conventional Commits prefixes (feat, fix, refactor, chore) enable automated versioning and changelogs. Good history makes git log, blame and bisect useful years later.

**What not to commit**

Secrets: once pushed, consider them leaked even if deleted later, because history and forks keep them; rotate immediately. Large data and binaries bloat every clone forever; use Git LFS for necessary binaries and keep data in storage. Generated files (target/, dbt artifacts, .terraform, __pycache__) belong in .gitignore. Secret scanning with push protection blocks many mistakes before they land.

**Configuration**

git config --global user.name and user.email set identity (use the email the hosting service knows, or a no-reply address for privacy). core.autocrlf handles Windows line endings; .gitattributes with text=auto eol=lf is more reliable for teams. Signing commits (GPG or SSH keys) proves authorship and can be required by branch protection.

**Useful investigation commands**

git log -p file shows its changes over time, git log -S "text" finds commits that added or removed text, git blame shows who last changed each line, git show SHA displays a commit, and git bisect performs a binary search over history to find which commit introduced a bug, which is very effective for "the numbers changed sometime last month".

**Content addressing in practice**

```bash
git init -q -b main repo && cd repo
printf "select 1\n" > a.sql && cp a.sql b.sql
git add . && git commit -qm "two identical files"
git ls-tree HEAD | awk '{print $3}' | uniq | wc -l
git cat-file -t "$(git rev-parse HEAD)"
```

**Output:** 1 / commit. Two files with the same content are stored as one blob; the commit is an object like any other.

**git bisect finds the breaking commit**

```bash
git init -q -b main repo && cd repo
for i in 1 2 3 4 5 6 7 8; do if [ $i -ge 6 ]; then v=bad; else v=ok; fi; echo "$v" > status; echo "$i" > n; git add .; git commit -qm "commit $i"; done
git bisect start HEAD "HEAD~7" > /dev/null
git bisect run sh -c 'grep -q ok status' > /dev/null
git log --format=%s -1 refs/bisect/bad
```

**Output:** commit 6. Bisect tested only a few commits to find where the result first went wrong.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Hosted Git | CodeCommit (most teams use GitHub or GitLab) | Secure Source Manager |
| Connect repositories to builds | CodeConnections | Cloud Build repositories |

## Examples

**Shell: first commits (tested in Git Bash)**

```bash
git init -q -b main repo && cd repo
printf "data/\n.env\n" > .gitignore
printf "select 1\n" > model.sql
mkdir data && printf "x\n" > data/big.csv
git add .
git status --short
git commit -qm "Add model and gitignore"
printf "select 2\n" > model.sql
git diff --stat
```

**Output:** A  .gitignore / A  model.sql / model.sql | 2 +- / 1 file changed, 1 insertion(+), 1 deletion(-). data/ is ignored.

**Shell: history (tested in Git Bash)**

```bash
git init -q -b main repo && cd repo
for i in 1 2 3; do echo "$i" > f.txt; git add f.txt; git commit -qm "Change $i"; done
git log --oneline | wc -l
git log --format="%s" -1
```

**Output:** 3 / Change 3

**Python: commits are content hashes**

```python
import hashlib

def blob_id(content: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()

print(blob_id(b"select 1\n")[:12])
```

**Output:** 82198eaf87be, the same ID that git hash-object prints for a file containing select 1. Git stores files by the hash of their content.

## Common Pitfalls

- Committing secrets, data files or large binaries
- Huge commits mixing unrelated changes
- Messages like "fix" or "wip"
- Working directly on main without pull requests

## Interview Questions

**1. What is the staging area?**

An intermediate area where you choose which changes go into the next commit.

**2. fetch or pull?**

fetch downloads new commits without changing your branch. pull is fetch plus merge or rebase.

**3. What should never be committed?**

Secrets, credentials, large data files, generated artifacts and local environments.

## Interview Answers in Depth

**Someone pushed an API key to the repository. What do you do?**

**Strong answer:** Revoke and rotate the key immediately, because it must be treated as leaked. Then remove it from the code, and if needed rewrite history with git filter-repo and coordinate force pushes, check access logs for misuse, and enable secret scanning with push protection to prevent repeats.

**Follow-up: is deleting it in a new commit enough?** No, it remains in history and in clones.

**What is a branch in Git?**

**Strong answer:** A movable reference to a commit. Commits point to parents, so a branch implies its whole history.

**How do you find which commit changed a metric's logic?**

**Strong answer:** git log -S for the expression, git blame on the model, or git bisect with a test that checks the output.

**Trap:** describing Git branches as copies of the files.

## Links

- Branching, Merging and Rebasing
- Secrets Management
