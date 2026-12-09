//> using scala 3.3
// Collections: Find a running total

println(List(10, 20, 30).scanLeft(0)(_ + _).tail)

// Output: List(10, 30, 60)
