# Branching, Merging and Rebasing: Shell: fast-forward versus merge commit (tested in Git Bash)

git init -q -b main repo && cd repo
echo a > a.txt && git add . && git commit -qm "base"
git switch -qc feature && echo b > b.txt && git add . && git commit -qm "feature work"
git switch -q main && git merge -q feature && git log --oneline | wc -l
git switch -qc other && echo c > c.txt && git add . && git commit -qm "other work"
git switch -q main && echo d > d.txt && git add . && git commit -qm "main work"
git merge -q --no-edit other && git log --oneline --merges | wc -l

# Output: 2 / 1. The first merge was a fast-forward (no merge commit), the second needed a merge commit because both branches moved.
