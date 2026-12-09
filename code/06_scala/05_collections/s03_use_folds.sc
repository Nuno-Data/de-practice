//> using scala 3.3
// Collections: Use folds

val counts = List("a", "b", "a").foldLeft(Map.empty[String, Int]) { (result, value) =>
  result.updated(value, result.getOrElse(value, 0) + 1)
}
println(counts.toList.sorted)

// Output: List((a,2), (b,1))
