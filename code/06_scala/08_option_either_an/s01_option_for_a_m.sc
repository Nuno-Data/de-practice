//> using scala 3.3
// Option, Either and Try: Option for a missing value

val cities = Map(1 -> "Porto")
println(cities.get(1).map(_.toUpperCase).getOrElse("Unknown"))
println(cities.get(99).map(_.toUpperCase).getOrElse("Unknown"))

// Output: PORTO, then Unknown
