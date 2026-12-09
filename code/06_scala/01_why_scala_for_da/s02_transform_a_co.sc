//> using scala 3.3
// Why Scala for Data Engineering: Transform a collection

case class Order(id: Int, city: String, total: BigDecimal)

val orders = List(Order(1, "Porto", 50), Order(2, "Lisbon", 20), Order(3, "Porto", 30))
val revenue = orders.groupMapReduce(_.city)(_.total)(_ + _)
println(revenue("Porto"))

// Output: 80
