# Undoing Changes and Resolving Conflicts: Recover a deleted branch from the reflog

git init -q -b main repo && cd repo
echo a > a && git add . && git commit -qm base
git switch -qc experiment && echo b > b && git add . && git commit -qm "valuable work"
git switch -q main && git branch -qD experiment
sha=$(git reflog --format="%h %gs" | grep "commit: valuable work" | cut -d" " -f1)
git switch -qc experiment "$sha" && git log --format=%s -1

# Output: valuable work. The branch was deleted, but the commit was still reachable through the reflog.
