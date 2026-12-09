# Undoing Changes and Resolving Conflicts: Shell: recover a commit after reset --hard (tested in Git Bash)

git init -q -b main repo && cd repo
echo 1 > f && git add . && git commit -qm one
echo 2 > f && git commit -qam two
git reset -q --hard HEAD~1
git log --format=%s | head -1
git reset -q --hard "HEAD@{1}"
git log --format=%s | head -1

# Output: one / two. The reflog remembers where HEAD was, so the "lost" commit comes back.
