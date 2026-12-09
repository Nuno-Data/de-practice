# Git Fundamentals: git bisect finds the breaking commit

git init -q -b main repo && cd repo
for i in 1 2 3 4 5 6 7 8; do if [ $i -ge 6 ]; then v=bad; else v=ok; fi; echo "$v" > status; echo "$i" > n; git add .; git commit -qm "commit $i"; done
git bisect start HEAD "HEAD~7" > /dev/null
git bisect run sh -c 'grep -q ok status' > /dev/null
git log --format=%s -1 refs/bisect/bad

# Output: commit 6. Bisect tested only a few commits to find where the result first went wrong.
