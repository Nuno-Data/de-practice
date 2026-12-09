# Pipeline Performance and Parallelism: Processes for CPU-bound work

from concurrent.futures import ProcessPoolExecutor

def work(n):
    return sum(i * i for i in range(n))

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as ex:
        out = list(ex.map(work, [200_000] * 8))
    print(len(out), out[0])

# Output: 8 2666646666700000. Each process has its own interpreter and GIL, so CPU work runs in parallel; the if __name__ guard is required on Windows and macOS.
