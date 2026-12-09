//> using scala 3.3
// Collections: Process batches

val batches = Iterator.range(0, 7).grouped(3).map(_.toList).toList
println(batches)

// Output: List(List(0, 1, 2), List(3, 4, 5), List(6))
