//> using scala 3.3
// Futures and Concurrency: Limit concurrency with batches

import scala.concurrent.*
import scala.concurrent.duration.*
import ExecutionContext.Implicits.global

def process(batch: List[Int]): Future[List[Int]] = Future.sequence(batch.map(n => Future(n * 2)))
val start = Future.successful(List.empty[Int])
val result = List(1, 2, 3, 4, 5).grouped(2).foldLeft(start) { (done, batch) =>
  done.flatMap(values => process(batch).map(next => values ++ next))
}
println(Await.result(result, 5.seconds))

// Output: List(2, 4, 6, 8, 10)
