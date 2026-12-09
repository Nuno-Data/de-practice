//> using scala 3.3
// Collections: Join by a key

val customers = Map(1 -> "Ana", 2 -> "Rui")
val orders = List((10, 1), (11, 99))
val joined = orders.map((orderId, customerId) => (orderId, customers.get(customerId)))
println(joined)

// Output: List((10,Some(Ana)), (11,None))
