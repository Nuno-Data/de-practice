//> using scala 3.3
// Classes, Objects and Traits: Use an object for stateless functions

object Cleaner:
  def city(value: String): String = value.trim.toLowerCase.capitalize

println(Cleaner.city(" PORTO "))

// Output: Porto
