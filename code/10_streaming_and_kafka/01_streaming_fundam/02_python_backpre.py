# Streaming Fundamentals: Python: backpressure with a bounded queue

import asyncio

async def main():
    queue, processed, peak = asyncio.Queue(maxsize=2), [], 0

    async def produce():
        nonlocal peak
        for value in range(5):
            await queue.put(value)
            peak = max(peak, queue.qsize())
        await queue.put(None)

    async def consume():
        while (value := await queue.get()) is not None:
            await asyncio.sleep(0.001)
            processed.append(value)

    await asyncio.gather(produce(), consume())
    print(processed, peak <= 2)

asyncio.run(main())

# Output: [0, 1, 2, 3, 4] True
