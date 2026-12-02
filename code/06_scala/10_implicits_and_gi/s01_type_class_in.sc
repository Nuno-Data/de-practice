//> using scala 3.3
// Implicits and Givens: Type class in Scala 3

trait Encoder[A]:
  def encode(value: A): String

given Encoder[Int] with
  def encode(value: Int): String = value.toString
given Encoder[String] with
  def encode(value: String): String = s"'$value'"

def encode[A](value: A)(using encoder: Encoder[A]): String = encoder.encode(value)
println(encode(42))
println(encode("Porto"))

// Output: 42, then 'Porto'
