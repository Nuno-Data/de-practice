//> using scala 2.13
// Implicits and Givens: Type class in Scala 2.13

object Encoding {
  trait Encoder[A] { def encode(value: A): String }
  implicit val intEncoder: Encoder[Int] = new Encoder[Int] {
    def encode(value: Int): String = value.toString
  }
  def encode[A](value: A)(implicit encoder: Encoder[A]): String = encoder.encode(value)
}
import Encoding._
println(encode(42))

// Output: 42
