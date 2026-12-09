# Permissions and Users: Python: octal to rwx

import stat

for mode in (0o644, 0o755, 0o600, 0o640):
    print(oct(mode), stat.filemode(stat.S_IFREG | mode))

# Output: 0o644 -rw-r--r-- / 0o755 -rwxr-xr-x / 0o600 -rw------- / 0o640 -rw-r-----
