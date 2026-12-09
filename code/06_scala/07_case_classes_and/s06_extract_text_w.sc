//> using scala 3.3
// Case Classes and Pattern Matching: Extract text with a pattern

val OrderPattern = raw"order-(\d+)".r
val result = "order-42" match
  case OrderPattern(id) => id.toInt
  case _ => -1
println(result)

// Output: 42
