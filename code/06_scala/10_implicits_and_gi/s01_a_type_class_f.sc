//> using scala 3.3
// Implicits and Givens: A type class for row encoding

trait ToRow[A]:
  def row(a: A): List[String]
case class Order(id: Int, city: String)
object Order:
  given ToRow[Order] with
    def row(o: Order) = List(o.id.toString, o.city)
given [A](using t: ToRow[A]): ToRow[List[A]] with
  def row(xs: List[A]) = xs.flatMap(t.row)
extension [A](a: A)(using t: ToRow[A]) def toRow: List[String] = t.row(a)
println(Order(1, "Porto").toRow)
println(List(Order(1, "Porto"), Order(2, "Faro")).toRow)

// Output: List(1, Porto), then List(1, Porto, 2, Faro). The encoder for a list was derived from the encoder of its element.
