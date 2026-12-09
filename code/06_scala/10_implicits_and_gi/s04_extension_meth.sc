//> using scala 3.3
// Implicits and Givens: Extension method in Scala 3

extension (value: String)
  def cleanCity: String = value.trim.toLowerCase.capitalize

println(" PORTO ".cleanCity)

// Output: Porto
