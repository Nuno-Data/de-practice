//> using scala 3.3
// Case Classes and Pattern Matching: Update nested data

case class Address(city: String)
case class Customer(id: Int, address: Address)

val customer = Customer(1, Address("Porto"))
val moved = customer.copy(address = customer.address.copy(city = "Lisbon"))
println(moved.address.city)

// Output: Lisbon
