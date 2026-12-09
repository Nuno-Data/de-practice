//> using scala 3.3
// For Comprehensions: Filter and calculate

val values = for
  amount <- List(20, 50, 80)
  withTax = amount * 1.2
  if withTax > 50
yield withTax
println(values)

// Output: List(60.0, 96.0)
