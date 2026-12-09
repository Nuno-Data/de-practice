//> using scala 3.3
// Collections: Transform and summarize

case class Order(city: String, total: Int)
val orders = List(Order("Porto", 50), Order("Lisbon", 20), Order("Porto", 30))

val totals = orders.groupMapReduce(_.city)(_.total)(_ + _).toList.sortBy(_._1)
println(totals)

// Output: List((Lisbon,20), (Porto,80))
