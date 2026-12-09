//> using scala 3.3
// Case Classes and Pattern Matching: Versioned events as a sum type

enum Event:
  case OrderV1(id: Int, total: Double)
  case OrderV2(id: Int, cents: Long)
  case Unknown(kind: String)
import Event.*
def cents(e: Event): Either[String, Long] = e match
  case OrderV1(_, total) => Right(math.round(total * 100))
  case OrderV2(_, c) => Right(c)
  case Unknown(k) => Left(s"unknown event $k")
println(List(OrderV1(1, 10.5), OrderV2(2, 300), Unknown("X")).map(cents))

// Output: List(Right(1050), Right(300), Left(unknown event X))
