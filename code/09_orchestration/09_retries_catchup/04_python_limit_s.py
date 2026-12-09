# Retries, Catchup and Backfills: Python: limit simultaneous backfills

import asyncio

async def main():
    limit, active, peak = asyncio.Semaphore(2), 0, 0

    async def run(day):
        nonlocal active, peak
        async with limit:
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.01)
            active -= 1

    await asyncio.gather(*(run(day) for day in range(6)))
    print(peak)

asyncio.run(main())

# Output: 2
