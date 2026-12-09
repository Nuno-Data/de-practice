# Futures and Concurrency

## Summary

A Future represents a result that may become available later. It requires an **ExecutionContext** and should be combined without blocking where possible.

## Key Concepts

| Feature | Purpose |
|---|---|
| Future | Asynchronous result |
| Promise | Completes a Future |
| ExecutionContext | Runs work |
| sequence | Combine several Futures |
| recover | Replace a failure |
| blocking | Marks work that may block |

- A Future usually starts when it is created
- Futures do not provide general cancellation
- Bound parallel work and protect shared state

## Deep Dive

**A value that will exist later**

A Future represents a computation that has started and will end with a value or a failure. You describe what to do with the result through map and flatMap, without blocking a thread. Two properties are important: it starts as soon as it is created, and its result is stored, so using it twice does not run it again.

**Execution contexts**

A Future needs threads, from an ExecutionContext. The global one has about as many as processor cores, good for calculation. If you run blocking calls there, such as JDBC or HTTP with a blocking client, eight slow calls on an eight-core machine stop everything else. Use a separate pool of bounded size for blocking work. That is the first thing to ask about in any code review with Futures.

**Sequential or parallel**

Creating futures before combining them runs them in parallel. Creating inside flatMap runs them in sequence. Future.sequence turns a list of futures into a future of a list, and traverse does it from inputs. Both start everything immediately: 10,000 inputs mean 10,000 tasks. Limit by groups, a semaphore, or a streaming library.

**Errors**

A failed future skips map and flatMap. recover replaces, recoverWith tries another. sequence fails with a failure, but does not cancel the other futures, which continue in the background and may still write. To collect all results, convert every one into a future of Try first.

**No cancellation**

A standard Future cannot be cancelled. A timeout with Await only stops waiting. The work continues. If you need cancellation and resource safety, look at effect libraries such as Cats Effect or ZIO, or structured concurrency in newer Java. Mention this limit: it is an expert answer.

**Await**

Blocking for a result belongs at the end of a main program or in tests. In the middle it wastes threads and can deadlock: all pool threads wait for tasks that need a thread of the same pool. That is thread starvation.

**Shared state**

A var changed from several futures is a race. Prefer returning values and combining them. If you need a counter, use AtomicLong. For maps, ConcurrentHashMap or TrieMap. An actor or queue gives one owner. Note that visibility between threads is not guaranteed without synchronization.

**Futures and Spark**

Spark distributes work already. On the driver, Futures can submit several independent jobs at once, with FAIR scheduling if desired. Inside a task, one future per row multiplies concurrency by the number of tasks: 200 tasks with 50 calls each are 10,000 simultaneous requests to a poor API. Calculate the product.

**Testing**

Use the testing library's asynchronous support, control the clock, and do not sleep to wait. Test failure and timeout paths.

| Need | Tool |
|---|---|
| Few blocking calls | Dedicated pool and Future |
| Many network calls | Non-blocking client, limited |
| Cancellation, resources | Effect library |
| Streams with backpressure | Streaming library |
| Data larger than one machine | Spark |

**Parallel and sequential, without measuring time**

```scala
import scala.concurrent.*, duration.*, java.util.concurrent.{CountDownLatch, TimeUnit, Executors}
given ec: ExecutionContextExecutorService = ExecutionContext.fromExecutorService(Executors.newFixedThreadPool(4))
def meet(latch: CountDownLatch) = Future { latch.countDown(); latch.await(300, TimeUnit.MILLISECONDS) }
val one = CountDownLatch(2)
val seq = for { a <- meet(one); b <- meet(one) } yield a && b
println(Await.result(seq, 5.seconds))
val two = CountDownLatch(2)
val (x, y) = (meet(two), meet(two))
println(Await.result(x.zip(y).map((a, b) => a && b), 5.seconds))
ec.shutdown()
```

**Output:** false, then true. The two sequential futures never meet, the two that were started first do.

**Collect every result, also the failures**

```scala
import scala.concurrent.*, duration.*, scala.util.*
import ExecutionContext.Implicits.global
def load(t: String) = Future(if t == "b" then sys.error("down") else t.toUpperCase)
val all = Future.traverse(List("a", "b", "c"))(t => load(t).transform(r => Success(t -> r.toEither.left.map(_.getMessage))))
println(Await.result(all, 5.seconds))
```

**Output:** List((a,Right(A)), (b,Left(down)), (c,Right(C)))

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Async Java SDK | AWS SDK for Java v2 async clients | Google Cloud Java async clients |
| Distributed workers | SQS with ECS or Lambda | Pub/Sub with Cloud Run |
| Distributed processing | EMR | Managed Service for Apache Spark |

## Examples

**Run and combine work**

```scala
import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

val work = List(1, 2, 3).map(n => Future(n * 10))
println(Await.result(Future.sequence(work), 5.seconds))
```

**Output:** List(10, 20, 30). Await is used here only to finish a small program.

**Create before combining**

```scala
import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

val first = Future(20)
val second = Future(30)
val total = for
  a <- first
  b <- second
yield a + b
println(Await.result(total, 5.seconds))
```

**Output:** 50

**Recover from a known failure**

```scala
import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

val work = Future("bad".toInt).recover { case _: NumberFormatException => -1 }
println(Await.result(work, 5.seconds))
```

**Output:** -1

**Limit concurrency with batches**

```scala
import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

def process(batch: List[Int]): Future[List[Int]] = Future.sequence(batch.map(n => Future(n * 2)))
val start = Future.successful(List.empty[Int])
val result = List(1, 2, 3, 4, 5).grouped(2).foldLeft(start) { (done, batch) =>
  done.flatMap(values => process(batch).map(next => values ++ next))
}
println(Await.result(result, 5.seconds))
```

**Output:** List(2, 4, 6, 8, 10)

**Protect a counter**

```scala
import java.util.concurrent.atomic.AtomicInteger
import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

val counter = AtomicInteger(0)
val work = (1 to 100).map(_ => Future(counter.incrementAndGet()))
Await.result(Future.sequence(work), 5.seconds)
println(counter.get())
```

**Output:** 100

## Common Pitfalls

- Blocking the shared execution context
- Starting an unlimited number of Futures
- Updating a var from several threads
- Using Futures inside Spark tasks without resource controls

## Interview Questions

**1. Future or Thread?**

A Future represents a result and is scheduled by an execution context. A Thread is an execution mechanism.

**2. Are Futures lazy?**

Usually no. They normally start when created.

**3. How do you limit parallelism?**

Use bounded executors, batches, streams or another concurrency control.

## Interview Answers in Depth

**How do you run several calls in parallel with Futures?**

**Strong answer:** Create them first, or use traverse, on a suitable context, then combine. I limit concurrency, use timeouts in the client, collect failures, and use a dedicated pool for blocking work.

**Trap:** calling them inside a for and believing that they are parallel.

**What is thread starvation?**

**Strong answer:** All threads of a pool are blocked waiting, so tasks that would release them cannot run. I avoid Await inside futures, separate blocking pools, and size them according to the downstream limit.

**Can you cancel a Future?**

**Strong answer:** Not the standard one. A timeout stops waiting, not the work. I use cancellable clients, interruptible tasks, or an effect library, and make operations idempotent.

## Links

- Concurrency: Threads, Processes, Async
- Pipeline Performance and Parallelism
