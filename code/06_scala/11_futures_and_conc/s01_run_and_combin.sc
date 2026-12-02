//> using scala 3.3
// Futures and Concurrency: Run and combine work

import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

val work = List(1, 2, 3).map(n => Future(n * 10))
println(Await.result(Future.sequence(work), 5.seconds))

// Output: List(10, 20, 30). Await is used here only to finish a small program.
