//> using scala 3.3
// For Comprehensions: Combine Options

val customers = Map(1 -> 10)
val accounts = Map(10 -> "active")
val status = for
  accountId <- customers.get(1)
  value <- accounts.get(accountId)
yield value
println(status)

// Output: Some(active)
