//> using scala 3.3
// Option, Either and Try: Quarantine with reasons and a balance check

enum Bad:
  case Missing(field: String)
  case NotNumber(field: String, value: String)
import Bad.*
def parse(row: Map[String, String]): Either[Bad, Int] =
  for
    raw <- row.get("total").toRight(Missing("total"))
    n <- raw.toIntOption.toRight(NotNumber("total", raw))
  yield n
val rows = List(Map("total" -> "10"), Map("x" -> "1"), Map("total" -> "abc"))
val (bad, good) = rows.map(parse).partitionMap(identity)
println((bad, good, bad.size + good.size == rows.size))

// Output: (List(Missing(total), NotNumber(total,abc)),List(10),true)
