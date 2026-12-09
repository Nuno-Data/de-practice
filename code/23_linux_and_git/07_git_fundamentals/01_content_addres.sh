# Git Fundamentals: Content addressing in practice

git init -q -b main repo && cd repo
printf "select 1\n" > a.sql && cp a.sql b.sql
git add . && git commit -qm "two identical files"
git ls-tree HEAD | awk '{print $3}' | uniq | wc -l
git cat-file -t "$(git rev-parse HEAD)"

# Output: 1 / commit. Two files with the same content are stored as one blob; the commit is an object like any other.
