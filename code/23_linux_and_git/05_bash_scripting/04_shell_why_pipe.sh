# Bash Scripting: Shell: why pipefail matters (tested in Git Bash)

bash -c 'false | true; echo "without pipefail: $?"'
bash -c 'set -o pipefail; false | true; echo "with pipefail: $?"'

# Output: without pipefail: 0 / with pipefail: 1
