//> using scala 3.3
// For Comprehensions: The same logic as a product and as a hash join

val orders = (1 to 2000).map(i => (i, i % 500))
val customers = (0 until 500).map(i => (i, s"c$i"))
var compared = 0
val slow = for (o, c) <- orders; (id, name) <- customers; if { compared += 1; c == id } yield (o, name)
val byId = customers.toMap
val fast = for (o, c) <- orders; name <- byId.get(c).toList yield (o, name)
println((compared, slow.sortBy(_._1) == fast.sortBy(_._1)))

// Output: (1000000,true). One million comparisons against 2,000 lookups, with the same result.
