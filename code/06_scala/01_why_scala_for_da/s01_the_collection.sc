//> using scala 3.3
// Why Scala for Data Engineering: The collection style that Spark copied

val lines = List("spark scala", "scala sql")
val counts = lines.flatMap(_.split(" ")).groupMapReduce(identity)(_ => 1)(_ + _)
println(counts.toList.sorted)

// Output: List((scala,2), (spark,1), (sql,1))
