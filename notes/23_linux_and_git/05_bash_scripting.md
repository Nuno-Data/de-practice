# Bash Scripting

## Summary

Bash scripts glue commands together: download files, call CLIs, run jobs, and check results. Robust scripts **fail early (set -euo pipefail), quote variables, check exit codes, and log clearly**. When logic grows, move to Python.

## Key Concepts

| Element | Example |
|---|---|
| Shebang | #!/usr/bin/env bash |
| Strict mode | set -euo pipefail |
| Variables | name="orders"; echo "${name}" |
| Command substitution | today=$(date +%F) |
| Default value | "${ENV:-dev}" |
| Conditions | if [[ -f "$file" ]]; then ... fi |
| Loops | for f in data/*.csv; do ...; done |
| Functions | log() { echo "$(date +%T) $*"; } |
| Exit code | $? is 0 for success |
| Cleanup | trap 'rm -rf "$tmp"' EXIT |

**Strict mode explained**

- -e: stop on the first failing command
- -u: error on undefined variables
- -o pipefail: a pipeline fails if any command in it fails

**Quoting**

- Always quote "$var" so spaces and empty values do not break commands
- Single quotes keep text literal, double quotes expand variables

## Deep Dive

**Where bash fits**

Bash is the language of glue: CI steps, container entrypoints, deployment helpers, small wrappers around CLIs (aws, gcloud, bq, dbt). Its strengths are starting processes and connecting them. Its weaknesses are data structures, error handling and testing. A practical rule: if a script grows beyond about 100 lines, needs JSON parsing, or has complex branching, rewrite it in Python.

**Strict mode and its limits**

set -euo pipefail makes scripts stop on errors, undefined variables and failed pipeline stages. It has gaps: commands in if conditions or with || do not trigger -e, failures inside command substitution in some contexts are ignored, and functions called in conditions lose -e. So check important results explicitly and test failure paths. Add set -x temporarily (or bash -x script.sh) to trace each command when debugging.

**Quoting rules**

Unquoted $var undergoes word splitting and glob expansion: a file named "sales 2026.csv" becomes two arguments, and an empty variable disappears, which can turn rm -rf "$dir"/* into rm -rf /*. Quote every expansion: "$var", "$@", "$(cmd)". Use arrays for lists of arguments: args=(--project "$p" --location EU); bq "${args[@]}". [[ ]] is safer than [ ] for tests.

**Parameters and defaults**

${VAR:-default} uses a default if unset or empty, ${VAR:?message} fails with a message if missing, which documents required inputs. getopts parses short options; for longer interfaces use Python's argparse instead. Positional parameters are $1, $2, and "$@" keeps arguments intact.

**Error handling and cleanup**

trap 'cleanup' EXIT runs on any exit; trap on ERR can log the failing line with $LINENO. Create temporary files with mktemp, never fixed names in /tmp (security and collisions). Return meaningful exit codes, since CI and orchestrators decide success by them.

**Idempotent scripts**

Running a script twice should not break or duplicate: mkdir -p, write to a temporary file and mv atomically into place, check before creating cloud resources, and use flags like --if-not-exists. This mirrors idempotent pipeline design.

**Logging**

Prefix messages with timestamps and levels, send diagnostics to stderr (>&2) and data to stdout, so pipelines can consume output. Never echo secrets; with set -x, disable tracing around sensitive commands.

**Portability**

#!/usr/bin/env bash finds bash on PATH. macOS ships an old bash 3.2 and BSD versions of sed, date and grep, which differ from GNU tools in CI. Containers may have only sh (dash or busybox), which lacks arrays and [[ ]]. Test where it runs.

**Quality tools**

shellcheck finds most bash bugs: unquoted variables, useless cat, unreachable code, wrong test syntax. Run it in CI and pre-commit. shfmt formats scripts. bats-core allows unit tests for shell functions.

**Unquoted variables split file names**

```bash
touch "sales 2026.csv"
f="sales 2026.csv"
bash -c 'echo "unquoted args: $#"' _ $f
bash -c 'echo "quoted args: $#"' _ "$f"
```

**Output:** unquoted args: 2 / quoted args: 1. Without quotes the name is split into two arguments, and commands act on files that do not exist.

**Required parameters and atomic writes**

```bash
cat > export.sh <<'EOF'
set -euo pipefail
: "${TARGET:?TARGET must be set}"
tmp=$(mktemp "$TARGET.XXXX")
printf "id\n1\n2\n" > "$tmp"
mv "$tmp" "$TARGET"
echo "wrote $(wc -l < "$TARGET") lines"
EOF
bash export.sh 2>&1 | sed 's/.*: //' || true
TARGET=out.csv bash export.sh
```

**Output:** TARGET must be set / wrote 3 lines. The script refuses to run without its input, and readers never see a half-written file because mv replaces it in one step.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| CLI used in scripts | aws s3 cp, aws sts get-caller-identity | gcloud storage cp, bq query |
| Scripts on start-up | EC2 user data | Startup scripts in metadata |

## Examples

**Shell: a safe loader script (tested in Git Bash)**

```bash
mkdir -p in out
printf "a\n" > in/one.csv
printf "b\nc\n" > in/two.csv
cat > load.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
log() { echo "[$1] ${*:2}"; }
total=0
for f in in/*.csv; do
  n=$(wc -l < "$f")
  total=$((total + n))
  cp "$f" "out/$(basename "$f")"
  log INFO "loaded $f rows=$n"
done
log INFO "total=$total env=${ENV:-dev}"
EOF
bash load.sh
```

**Output:** [INFO] loaded in/one.csv rows=1 / [INFO] loaded in/two.csv rows=2 / [INFO] total=3 env=dev

**Shell: why pipefail matters (tested in Git Bash)**

```bash
bash -c 'false | true; echo "without pipefail: $?"'
bash -c 'set -o pipefail; false | true; echo "with pipefail: $?"'
```

**Output:** without pipefail: 0 / with pipefail: 1

**Shell: cleanup with trap (tested in Git Bash)**

```bash
bash -c 'tmp=$(mktemp -d); trap "rm -rf \"$tmp\"; echo cleaned" EXIT; touch "$tmp/part"; exit 3' || echo "exit $?"
```

**Output:** cleaned / exit 3. The temporary directory is removed even when the script fails.

## Common Pitfalls

- Unquoted variables with spaces or empty values
- Parsing ls output instead of using globs
- Scripts that continue after a failed command
- Large business logic in bash without tests

## Interview Questions

**1. What does set -euo pipefail do?**

Exit on errors, on undefined variables, and on failures anywhere in a pipeline.

**2. Why quote variables?**

Unquoted values are split on spaces and expanded as globs, and empty values disappear.

**3. When do you use Python instead of bash?**

When there is real logic, data parsing, error handling or a need for tests.

## Interview Answers in Depth

**Review this script: for f in $(ls data); do cat $f >> all.csv; done**

**Strong answer:** Parsing ls breaks on spaces, the variable is unquoted, the path is wrong because ls returns names without the data/ prefix, there is no strict mode, rerunning appends duplicates, and the header repeats. Better: set -euo pipefail, for f in data/*.csv with quotes, write to a temp file and move, or simply use DuckDB to read all files.

**Follow-up: how would you test it?** shellcheck, a bats test with sample files, and a run in CI.

**When do you move from bash to Python?**

**Strong answer:** When the script needs data structures, parsing JSON or CSV correctly, retries, complex errors, or unit tests.

**What does ${VAR:?} do?**

**Strong answer:** Fails with a message when the variable is unset or empty, documenting required inputs.

**Trap:** believing set -e catches every failure.

## Links

- Text Processing: grep, sed, awk
- Error Handling and Logging
