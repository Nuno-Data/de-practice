//> using scala 3.3
// Option, Either and Try: Collect several errors

case class Row(id: String, total: String)
def errors(row: Row): List[String] = List(
  Option.when(row.id.toIntOption.isEmpty)("bad id"),
  Option.when(row.total.toDoubleOption.isEmpty)("bad total")
).flatten

println(errors(Row("x", "y")))

// Output: List(bad id, bad total)
