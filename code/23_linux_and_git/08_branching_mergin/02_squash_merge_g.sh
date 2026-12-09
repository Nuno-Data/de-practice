# Branching, Merging and Rebasing: Squash merge gives one commit per pull request

git init -q -b main repo && cd repo
echo a > a && git add . && git commit -qm base
git switch -qc feature && for i in 1 2 3; do echo $i > f$i; git add .; git commit -qm "wip $i"; done
git switch -q main && git merge -q --squash feature > /dev/null && git commit -qm "Add feature files (#42)"
git log --format=%s | head -2 | tr '\n' ','; echo

# Output: Add feature files (#42),base,. The three work-in-progress commits became one clean commit on main.
