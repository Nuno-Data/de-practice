//> using scala 3.3
// Classes, Objects and Traits: An object that cannot be invalid

final class Percent private (val value: Int)
object Percent:
  def from(v: Int): Either[String, Percent] =
    if v >= 0 && v <= 100 then Right(new Percent(v)) else Left(s"$v is out of range")
println(List(50, 120).map(v => Percent.from(v).map(_.value)))

// Output: List(Right(50), Left(120 is out of range))
