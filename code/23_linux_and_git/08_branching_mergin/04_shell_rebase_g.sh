# Branching, Merging and Rebasing: Shell: rebase gives a linear history (tested in Git Bash)

git init -q -b main repo && cd repo
echo a > a.txt && git add . && git commit -qm "base"
git switch -qc feature && echo b > b.txt && git add . && git commit -qm "feature"
git switch -q main && echo m > m.txt && git add . && git commit -qm "main moved"
git switch -q feature && git rebase -q main
git log --format="%s" | tr '\n' ',' ; echo
git log --merges --oneline | wc -l

# Output: feature,main moved,base, / 0. The feature commit now sits on top of main, with no merge commit.
