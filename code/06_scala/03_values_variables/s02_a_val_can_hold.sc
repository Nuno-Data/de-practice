//> using scala 3.3
// Values, Variables and Types: A val can hold a mutable collection

import scala.collection.mutable.ListBuffer

val values = ListBuffer(1)
values += 2
println(values.toList)

// Output: List(1, 2)
