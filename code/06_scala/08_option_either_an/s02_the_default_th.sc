//> using scala 3.3
// Option, Either and Try: The default that changes an average

val amounts = List(Some(10.0), None, Some(20.0))
println((amounts.map(_.getOrElse(0.0)).sum / amounts.size, amounts.flatten.sum / amounts.flatten.size))

// Output: (10.0,15.0)
