# Branching, Merging and Rebasing

## Summary

A **branch is a movable pointer to a commit**, so creating one is instant. Work is combined by **merging** (keeps history as it happened, may add a merge commit) or **rebasing** (replays commits on a new base for a linear history). Never rebase commits others already use.

## Key Concepts

| Operation | Result |
|---|---|
| git switch -c feature | New branch from the current commit |
| git merge feature | Fast-forward if possible, otherwise a merge commit |
| git merge --no-ff | Always create a merge commit |
| git merge --squash | Combine all changes into one new commit |
| git rebase main | Replay my commits on top of main |
| git rebase -i | Edit, squash, reorder commits before sharing |
| git cherry-pick SHA | Copy one commit to the current branch |

**Merge or rebase**

- Merge: true history, safe on shared branches, noisier graph
- Rebase: linear history, rewrites commits, use only on your own branches
- Teams often rebase locally and squash merge pull requests

**Branching strategies**

- Trunk-based: short-lived branches merged into main daily
- GitFlow: develop, feature, release and hotfix branches, for versioned releases
- Release branches for supported versions

## Deep Dive

**What merging really does**

Git finds the merge base (the most recent common ancestor), compares each side's changes to it, and combines them. Changes to different lines or files merge automatically; changes to the same lines conflict. If the target branch has no new commits, Git just moves the pointer (fast-forward). Otherwise it creates a merge commit with two parents, preserving exactly how the work happened.

**What rebasing really does**

git rebase main takes the commits on your branch since the merge base and replays them one by one on top of main, creating new commits with new hashes. The result looks as if you started from the latest main. Conflicts are resolved per replayed commit. Because the old commits are replaced, anyone who has them now holds a diverged history, which is why rebasing shared branches causes trouble. After rebasing your own pushed branch, push with --force-with-lease, which refuses if someone else pushed in the meantime.

**Interactive rebase**

git rebase -i lets you reorder, squash, fixup, reword or drop commits before sharing. git commit --fixup SHA plus rebase -i --autosquash automates folding review fixes into the right commits. The goal is a history of meaningful steps instead of "fix typo" noise.

**Merge methods for pull requests**

Merge commit: keeps all branch commits plus a merge commit; complete but noisy. Squash: one commit per pull request on main; clean, easy to revert, loses intermediate history. Rebase and merge: replays commits linearly onto main. Many data teams squash, because a pull request is the unit of change, review and revert. Whatever the choice, be consistent.

**Branching strategies**

Trunk-based development: short branches merged daily, feature flags for unfinished work, main always deployable; supports continuous delivery and fewer conflicts. GitFlow: long-lived develop and main, release and hotfix branches; suits products with versioned releases, adds overhead for continuously deployed pipelines. Release branches: cut from main to stabilize and patch supported versions. Environment branches (dev, staging, prod branches) are common in data teams but tend to drift; prefer promoting the same commit or artifact through environments.

**Conflicts in data projects**

SQL models, YAML schema files and lock files conflict often when many people add entries to the same list. Mitigations: small files per model, sorted lists, regenerating lock files rather than hand-merging them, and merging main often (or rebasing) to keep branches close to it.

**cherry-pick**

Copies a commit onto another branch, creating a new commit with the same change. Useful for hotfixes to a release branch. Overuse leads to duplicated changes and confusing history; prefer merging when possible.

**Merge base and ahead/behind**

```bash
git init -q -b main repo && cd repo
echo a > a && git add . && git commit -qm base
git switch -qc feature && for i in 1 2; do echo $i > f$i; git add .; git commit -qm "feature $i"; done
git switch -q main && for i in 1 2 3; do echo $i > m$i; git add .; git commit -qm "main $i"; done
git log --format=%s -1 "$(git merge-base main feature)"
git rev-list --left-right --count main...feature
```

**Output:** base / 3 2. Main is 3 commits ahead and the feature 2 commits ahead of their common ancestor; a merge must combine both sides.

**Squash merge gives one commit per pull request**

```bash
git init -q -b main repo && cd repo
echo a > a && git add . && git commit -qm base
git switch -qc feature && for i in 1 2 3; do echo $i > f$i; git add .; git commit -qm "wip $i"; done
git switch -q main && git merge -q --squash feature > /dev/null && git commit -qm "Add feature files (#42)"
git log --format=%s | head -2 | tr '\n' ','; echo
```

**Output:** Add feature files (#42),base,. The three work-in-progress commits became one clean commit on main.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Branch-based deployment triggers | CodePipeline triggers on branches | Cloud Build triggers on branches and tags |

## Examples

**Shell: fast-forward versus merge commit (tested in Git Bash)**

```bash
git init -q -b main repo && cd repo
echo a > a.txt && git add . && git commit -qm "base"
git switch -qc feature && echo b > b.txt && git add . && git commit -qm "feature work"
git switch -q main && git merge -q feature && git log --oneline | wc -l
git switch -qc other && echo c > c.txt && git add . && git commit -qm "other work"
git switch -q main && echo d > d.txt && git add . && git commit -qm "main work"
git merge -q --no-edit other && git log --oneline --merges | wc -l
```

**Output:** 2 / 1. The first merge was a fast-forward (no merge commit), the second needed a merge commit because both branches moved.

**Shell: rebase gives a linear history (tested in Git Bash)**

```bash
git init -q -b main repo && cd repo
echo a > a.txt && git add . && git commit -qm "base"
git switch -qc feature && echo b > b.txt && git add . && git commit -qm "feature"
git switch -q main && echo m > m.txt && git add . && git commit -qm "main moved"
git switch -q feature && git rebase -q main
git log --format="%s" | tr '\n' ',' ; echo
git log --merges --oneline | wc -l
```

**Output:** feature,main moved,base, / 0. The feature commit now sits on top of main, with no merge commit.

## Common Pitfalls

- Rebasing a shared branch and force pushing over colleagues' work
- Long-lived branches with painful merges
- Merging main into a feature branch many times, creating a messy history
- Cherry-picking instead of merging, then losing track of what is where

## Interview Questions

**1. Merge or rebase?**

Merge keeps true history and is safe for shared branches. Rebase makes history linear and suits local branches before a pull request.

**2. What is a fast-forward merge?**

When the target branch has no new commits, Git just moves its pointer forward.

**3. Why not rebase a shared branch?**

It rewrites commits, so others' copies diverge and their work can be lost on force push.

## Interview Answers in Depth

**Explain merge versus rebase, and what your team does.**

**Strong answer:** Both integrate changes. Merge keeps true history and adds a merge commit when both sides moved. Rebase replays my commits onto the latest main for a linear history but rewrites hashes, so only on my own branches. In practice I rebase my branch on main before review, push with force-with-lease, and the pull request is squash-merged.

**Follow-up: what does force-with-lease protect against?** Overwriting commits someone else pushed since my last fetch.

**Which branching strategy would you choose for a dbt project?**

**Strong answer:** Trunk-based with short-lived branches, pull requests with slim CI, and deployment of main to environments, not separate long-lived environment branches.

**Trap:** dev, test and prod branches that drift and need manual syncing.

**When would you cherry-pick?**

**Strong answer:** To bring a specific fix to a release branch. Not as a regular way to move features.

## Links

- Continuous Integration
- Undoing Changes and Resolving Conflicts
