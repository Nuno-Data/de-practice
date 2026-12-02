//> using scala 3.3
// Case Classes and Pattern Matching: Copy an immutable record

case class Order(id: Int, status: String)

val original = Order(1, "new")
val updated = original.copy(status = "paid")
println(original)
println(updated)
println(original == Order(1, "new"))

// Output: Order(1,new), Order(1,paid), true
