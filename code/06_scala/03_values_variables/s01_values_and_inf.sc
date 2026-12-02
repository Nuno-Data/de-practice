//> using scala 3.3
// Values, Variables and Types: Values and inferred types

val city = "Porto"
val orders: Int = 2
var total = BigDecimal("20.50")
total += BigDecimal("9.50")
println(s"$city: $orders orders, $total total")

// Output: Porto: 2 orders, 30.00 total
