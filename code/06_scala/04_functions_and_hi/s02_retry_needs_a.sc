//> using scala 3.3
// Functions and Higher-Order Functions: Retry needs a by-name parameter

import scala.util.{Try, Success}
def retry[A](times: Int)(block: => A): Try[A] =
  Try(block) match
    case ok @ Success(_) => ok
    case _ if times > 1 => retry(times - 1)(block)
    case failed => failed
var calls = 0
println(retry(3) { calls += 1; if calls < 3 then sys.error("busy") else calls })

// Output: Success(3)
