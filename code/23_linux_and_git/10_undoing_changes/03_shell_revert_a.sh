# Undoing Changes and Resolving Conflicts: Shell: revert a pushed commit (tested in Git Bash)

git init -q -b main repo && cd repo
echo "rate=0.23" > config && git add . && git commit -qm "set rate"
echo "rate=23" > config && git commit -qam "bad change"
git revert --no-edit HEAD > /dev/null
cat config
git log --format="%s" | head -1

# Output: rate=0.23 / Revert "bad change". The bad commit stays in history and a new commit undoes it.
