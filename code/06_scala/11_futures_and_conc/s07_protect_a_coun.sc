//> using scala 3.3
// Futures and Concurrency: Protect a counter

import java.util.concurrent.atomic.AtomicInteger
import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

val counter = AtomicInteger(0)
val work = (1 to 100).map(_ => Future(counter.incrementAndGet()))
Await.result(Future.sequence(work), 5.seconds)
println(counter.get())

// Output: 100
