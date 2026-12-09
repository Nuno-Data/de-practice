# Git Fundamentals: Shell: history (tested in Git Bash)

git init -q -b main repo && cd repo
for i in 1 2 3; do echo "$i" > f.txt; git add f.txt; git commit -qm "Change $i"; done
git log --oneline | wc -l
git log --format="%s" -1

# Output: 3 / Change 3
