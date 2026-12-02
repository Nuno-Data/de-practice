//> using scala 3.3
// Functions and Higher-Order Functions: Combine functions

val trim: String => String = _.trim
val lower: String => String = _.toLowerCase
val clean = trim.andThen(lower)
println(clean("  PORTO "))

// Output: porto
