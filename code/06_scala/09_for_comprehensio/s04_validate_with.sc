//> using scala 3.3
// For Comprehensions: Validate with Either

def number(name: String, value: String): Either[String, Int] =
  value.toIntOption.toRight(s"bad $name")

val result = for
  id <- number("id", "7")
  total <- number("total", "x")
yield (id, total)
println(result)

// Output: Left(bad total)
