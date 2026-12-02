//> using scala 3.3
// Collections: Partition valid and invalid values

val (good, bad) = List("1", "x", "3").partition(_.toIntOption.isDefined)
println(s"$good $bad")

// Output: List(1, 3) List(x)
