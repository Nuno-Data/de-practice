//> using scala 3.3
// Functions and Higher-Order Functions: Why associativity matters

val xs = List(1, 2, 3, 4)
println((xs.reduce(_ - _), xs.grouped(2).map(_.reduce(_ - _)).reduce(_ - _)))
println((xs.reduce(_ + _), xs.grouped(2).map(_.reduce(_ + _)).reduce(_ + _)))

// Output: (-8,0), then (10,10). Subtraction gives another result when the data is split, addition does not.
