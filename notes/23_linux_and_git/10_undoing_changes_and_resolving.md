# Undoing Changes and Resolving Conflicts

## Summary

Git can undo almost anything if you pick the right command: **restore** for files, **revert** for shared commits, **reset** for local history, and **reflog** to recover what seemed lost. Conflicts happen when two branches change the same lines; you resolve them by editing, testing and committing.

## Key Concepts

| Situation | Command |
|---|---|
| Discard changes to a file | git restore file |
| Unstage a file | git restore --staged file |
| Fix the last commit (not pushed) | git commit --amend |
| Undo a pushed commit safely | git revert SHA (creates an inverse commit) |
| Move a local branch back | git reset --soft or --mixed or --hard SHA |
| Recover lost commits | git reflog, then git switch -c rescue SHA |
| Save work temporarily | git stash, git stash pop |
| Abort a merge or rebase | git merge --abort, git rebase --abort |

**reset modes**

- --soft: move the branch, keep changes staged
- --mixed (default): move the branch, keep changes unstaged
- --hard: move the branch and discard changes

**Conflicts**

- Markers <<<<<<<, =======, >>>>>>> show both versions
- Edit to the correct result, git add, then continue the merge or rebase
- Run tests after resolving: a clean merge can still be wrong
- Force push only with --force-with-lease, and only on your own branch

## Deep Dive

**Choose by question: shared or local?**

If commits are already shared (pushed to a branch others use, especially main), do not rewrite them: use git revert, which adds a new commit applying the inverse change. History stays intact and others can pull normally. If commits are only local or on your own branch, you may rewrite with reset, amend or interactive rebase, then force push with --force-with-lease if already pushed to your branch.

**restore, reset and revert compared**

git restore works on files: discard working changes (restore file) or unstage (restore --staged file). git reset moves the current branch pointer: --soft keeps changes staged, --mixed keeps them in the working directory, --hard throws them away; it is the tool for "undo my last commits locally". git revert creates a new commit and is the tool for shared history. git checkout used to do many of these jobs; switch and restore split them into clearer commands.

**Reverting merges and squash commits**

Reverting a merge commit needs -m 1 to say which parent is the mainline. Re-merging the same branch later requires reverting the revert, a classic surprise. With squash-merged pull requests, reverting is simple: one commit per change, which is one reason teams like squash merges.

**The safety net: reflog**

The reflog records every position of HEAD and branches for a period (90 days by default for reachable entries, 30 for unreachable). After a bad reset, rebase or deleted branch, git reflog shows earlier positions; git switch -c rescue HEAD@{2} or git reset --hard to that entry restores the work. Commits are only truly gone after garbage collection removes unreachable objects. Uncommitted changes, however, are not in the reflog, so commit or stash often.

**stash**

git stash saves uncommitted changes and cleans the working directory, useful before switching branches or pulling. git stash pop reapplies and removes the entry; apply keeps it. Stashes are easy to forget; prefer a work-in-progress commit on a branch for anything longer than a few minutes.

**Resolving conflicts well**

Understand both sides first: git log --merge, git diff, and the context of each change. Edit the file to the correct combination, not just one side; sometimes the right answer contains parts of both. For generated files (lock files, compiled manifests), regenerate instead of hand-editing. Use a merge tool (VS Code, IntelliJ) for complex conflicts. Enable rerere to remember resolutions you repeat during rebases. After resolving, run tests: a merge without textual conflicts can still be semantically wrong, for example a renamed column used by the other branch.

**Aborting and starting over**

git merge --abort, git rebase --abort and git cherry-pick --abort return to the state before the operation. When a rebase goes badly, aborting and merging instead is a valid choice.

**Undoing in production versus in Git**

Reverting a commit does not undo its effects on data. If a bad model change already wrote wrong data, revert the code and also rebuild or restore the affected tables, then communicate. For infrastructure, reverting Terraform code means applying the old configuration, which might recreate or change resources: read the plan.

**Recover a deleted branch from the reflog**

```bash
git init -q -b main repo && cd repo
echo a > a && git add . && git commit -qm base
git switch -qc experiment && echo b > b && git add . && git commit -qm "valuable work"
git switch -q main && git branch -qD experiment
sha=$(git reflog --format="%h %gs" | grep "commit: valuable work" | cut -d" " -f1)
git switch -qc experiment "$sha" && git log --format=%s -1
```

**Output:** valuable work. The branch was deleted, but the commit was still reachable through the reflog.

**reset modes side by side**

```bash
git init -q -b main repo && cd repo
echo 1 > f && git add . && git commit -qm one
for mode in soft mixed hard; do echo 2 > f && git commit -qam two && git reset -q --$mode HEAD~1 && echo "$mode: $(git status --short | tr -d '\n') $(cat f)"; git checkout -q -- f 2>/dev/null || true; git reset -q --hard; done
```

**Output:** soft: M  f 2 / mixed:  M f 2 / hard:  1. Soft keeps the change staged, mixed keeps it unstaged, hard discards it.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Undo a deployment rather than a commit | CodeDeploy rollback | Cloud Deploy rollback |

## Examples

**Shell: revert a pushed commit (tested in Git Bash)**

```bash
git init -q -b main repo && cd repo
echo "rate=0.23" > config && git add . && git commit -qm "set rate"
echo "rate=23" > config && git commit -qam "bad change"
git revert --no-edit HEAD > /dev/null
cat config
git log --format="%s" | head -1
```

**Output:** rate=0.23 / Revert "bad change". The bad commit stays in history and a new commit undoes it.

**Shell: a merge conflict (tested in Git Bash)**

```bash
git init -q -b main repo && cd repo
echo "limit 100" > q.sql && git add . && git commit -qm base
git switch -qc a && echo "limit 200" > q.sql && git commit -qam a
git switch -q main && echo "limit 500" > q.sql && git commit -qam main
git merge a > /dev/null || true
git status --short
grep -c "^<<<<<<<\|^=======\|^>>>>>>>" q.sql
echo "limit 200" > q.sql && git add q.sql && git commit -qm "merge a, keep 200"
git status --short | wc -l
```

**Output:** UU q.sql / 3 / 0. Both sides changed the line, Git marked the conflict, and after choosing a version and committing the tree is clean.

**Shell: recover a commit after reset --hard (tested in Git Bash)**

```bash
git init -q -b main repo && cd repo
echo 1 > f && git add . && git commit -qm one
echo 2 > f && git commit -qam two
git reset -q --hard HEAD~1
git log --format=%s | head -1
git reset -q --hard "HEAD@{1}"
git log --format=%s | head -1
```

**Output:** one / two. The reflog remembers where HEAD was, so the "lost" commit comes back.

## Common Pitfalls

- reset --hard on shared history, then force pushing
- git push --force instead of --force-with-lease
- Resolving conflicts by always taking one side without understanding
- Committing conflict markers

## Interview Questions

**1. How do you undo a commit that is already on main?**

git revert, which adds a new commit and keeps shared history intact.

**2. reset --soft, --mixed or --hard?**

They move the branch; soft keeps changes staged, mixed keeps them unstaged, hard discards them.

**3. You lost commits after a reset. What now?**

git reflog to find the commit and create a branch or reset to it.

## Interview Answers in Depth

**You merged a pull request that broke production numbers. What do you do in Git and beyond?**

**Strong answer:** Revert the squash commit on main through a pull request so CI deploys the previous logic, then repair data written by the bad version (rebuild affected models or restore table versions), reconcile, and tell consumers. Then add a test or data diff check that would have caught it.

**Follow-up: why not reset main and force push?** It rewrites shared history, breaks others' clones and bypasses review.

**You ran git reset --hard and lost your last commit. Can you recover?**

**Strong answer:** Yes, git reflog shows the previous HEAD; reset or create a branch at that entry. Uncommitted changes, though, are gone.

**How do you resolve a conflict in a lock file?**

**Strong answer:** Take one side and regenerate the lock file with the package tool, then run tests.

**Trap:** resolving conflicts by always choosing "ours" without reading.

## Links

- Branching, Merging and Rebasing
- Rollbacks and Deployment Strategies
