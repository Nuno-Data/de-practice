//> using scala 3.3
// Functions and Higher-Order Functions: Use a partial function

val values: List[Any] = List(1, "two", 3)
val numbers = values.collect { case number: Int => number }
println(numbers)

// Output: List(1, 3)
