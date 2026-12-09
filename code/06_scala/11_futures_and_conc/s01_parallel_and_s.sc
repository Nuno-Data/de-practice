//> using scala 3.3
// Futures and Concurrency: Parallel and sequential, without measuring time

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

// Output: false, then true. The two sequential futures never meet, the two that were started first do.
