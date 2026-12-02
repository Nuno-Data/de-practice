//> using scala 3.3
// Values, Variables and Types: Lazy evaluation

var calls = 0
lazy val settings = {
  calls += 1
  "loaded"
}
println(calls)
println(settings)
println(settings)
println(calls)

// Output: 0, loaded, loaded, 1
