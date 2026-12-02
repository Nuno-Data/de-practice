//> using scala 3.3
// For Comprehensions: See the equivalent calls

val result = List(1, 2).flatMap(x => List(10, 20).map(y => x * y))
println(result)

// Output: List(10, 20, 20, 40)
