//> using scala 3.3
// Option, Either and Try: Either for useful validation errors

def positive(value: String): Either[String, Int] =
  value.toIntOption.toRight("not an integer").filterOrElse(_ > 0, "must be positive")

println(positive("10"))
println(positive("0"))
println(positive("bad"))

// Output: Right(10), Left(must be positive), Left(not an integer)
