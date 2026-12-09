# Processes, Services and cron: Preventing overlapping runs with a lock

import os, tempfile

lock_path = os.path.join(tempfile.mkdtemp(), "orders.lock")

def try_lock(path):
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        return True
    except FileExistsError:
        return False

print(try_lock(lock_path), try_lock(lock_path))
os.remove(lock_path)
print(try_lock(lock_path))

# Output: True False / True. The second run finds the lock and skips, like flock -n in a crontab. Release the lock in a finally block or trap.
