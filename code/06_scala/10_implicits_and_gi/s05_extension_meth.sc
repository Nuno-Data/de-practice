//> using scala 2.13
// Implicits and Givens: Extension method in Scala 2.13

object Syntax {
  implicit class CityOps(private val value: String) {
    def cleanCity: String = value.trim.toLowerCase.capitalize
  }
}
import Syntax._
println(" PORTO ".cleanCity)

// Output: Porto
