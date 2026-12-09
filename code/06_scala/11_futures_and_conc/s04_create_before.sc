//> using scala 3.3
// Futures and Concurrency: Create before combining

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

// Output: 50
