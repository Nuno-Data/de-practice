# Permissions and Users: Python: umask

umask = 0o022
print(oct(0o666 & ~umask), oct(0o777 & ~umask))

# Output: 0o644 0o755. Files start from 666 and directories from 777, and umask removes bits.
