# Git Fundamentals: Shell: first commits (tested in Git Bash)

git init -q -b main repo && cd repo
printf "data/\n.env\n" > .gitignore
printf "select 1\n" > model.sql
mkdir data && printf "x\n" > data/big.csv
git add .
git status --short
git commit -qm "Add model and gitignore"
printf "select 2\n" > model.sql
git diff --stat

# Output: A  .gitignore / A  model.sql / model.sql | 2 +- / 1 file changed, 1 insertion(+), 1 deletion(-). data/ is ignored.
