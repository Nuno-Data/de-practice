//> using scala 3.3
// Option, Either and Try: Separate good and bad rows

val parsed = List("1", "x", "3").map(value => value.toIntOption.toRight(value))
val (bad, good) = parsed.partitionMap(identity)
println(s"bad=$bad good=$good")

// Output: bad=List(x) good=List(1, 3)
