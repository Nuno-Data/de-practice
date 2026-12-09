//> using scala 3.3
// Futures and Concurrency: Collect every result, also the failures

import scala.concurrent.*, duration.*, scala.util.*
import ExecutionContext.Implicits.global
def load(t: String) = Future(if t == "b" then sys.error("down") else t.toUpperCase)
val all = Future.traverse(List("a", "b", "c"))(t => load(t).transform(r => Success(t -> r.toEither.left.map(_.getMessage))))
println(Await.result(all, 5.seconds))

// Output: List((a,Right(A)), (b,Left(down)), (c,Right(C)))
