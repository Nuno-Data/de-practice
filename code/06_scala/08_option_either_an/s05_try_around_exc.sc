//> using scala 3.3
// Option, Either and Try: Try around exception-based code

import scala.util.Try

println(Try("42".toInt).map(_ + 1).getOrElse(-1))
println(Try("bad".toInt).toEither.isLeft)

// Output: 43, then true
