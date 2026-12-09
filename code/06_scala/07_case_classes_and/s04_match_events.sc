//> using scala 3.3
// Case Classes and Pattern Matching: Match events

enum Event:
  case Created(id: Int, total: BigDecimal)
  case Cancelled(id: Int)

def describe(event: Event): String = event match
  case Event.Created(id, total) if total > 50 => s"large $id"
  case Event.Created(id, _) => s"created $id"
  case Event.Cancelled(id) => s"cancelled $id"

println(describe(Event.Created(7, 80)))

// Output: large 7
