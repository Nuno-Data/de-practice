//> using scala 3.3
// Futures and Concurrency: Recover from a known failure

import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

val work = Future("bad".toInt).recover { case _: NumberFormatException => -1 }
println(Await.result(work, 5.seconds))

// Output: -1
