# Branching, Merging and Rebasing: Merge base and ahead/behind

git init -q -b main repo && cd repo
echo a > a && git add . && git commit -qm base
git switch -qc feature && for i in 1 2; do echo $i > f$i; git add .; git commit -qm "feature $i"; done
git switch -q main && for i in 1 2 3; do echo $i > m$i; git add .; git commit -qm "main $i"; done
git log --format=%s -1 "$(git merge-base main feature)"
git rev-list --left-right --count main...feature

# Output: base / 3 2. Main is 3 commits ahead and the feature 2 commits ahead of their common ancestor; a merge must combine both sides.
