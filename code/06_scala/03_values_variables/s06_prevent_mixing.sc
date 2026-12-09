//> using scala 3.3
// Values, Variables and Types: Prevent mixing identifiers (Scala 3)

object Ids:
  opaque type CustomerId = Int
  def customer(value: Int): CustomerId = value
  extension (id: CustomerId) def number: Int = id

val id = Ids.customer(7)
println(id.number)

// Output: 7
