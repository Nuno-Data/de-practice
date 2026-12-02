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

## Links

- Concurrency: Threads, Processes, Async
- Pipeline Performance and Parallelism
