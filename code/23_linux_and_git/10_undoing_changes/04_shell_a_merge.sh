# Undoing Changes and Resolving Conflicts: Shell: a merge conflict (tested in Git Bash)

git init -q -b main repo && cd repo
echo "limit 100" > q.sql && git add . && git commit -qm base
git switch -qc a && echo "limit 200" > q.sql && git commit -qam a
git switch -q main && echo "limit 500" > q.sql && git commit -qam main
git merge a > /dev/null || true
git status --short
grep -c "^<<<<<<<\|^=======\|^>>>>>>>" q.sql
echo "limit 200" > q.sql && git add q.sql && git commit -qm "merge a, keep 200"
git status --short | wc -l

# Output: UU q.sql / 3 / 0. Both sides changed the line, Git marked the conflict, and after choosing a version and committing the tree is clean.
