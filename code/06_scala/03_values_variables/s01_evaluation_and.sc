//> using scala 3.3
// Values, Variables and Types: Evaluation and overflow

var n = 0
def d = { n += 1; n }
lazy val l = { n += 10; n }
val v = { n += 100; n }
println((v, l, l, d, d))
println(Int.MaxValue + 1)
println((Array(1) == Array(1), Array(1).sameElements(Array(1))))
println((Option(null), Some(null)))

// Output: (100,110,110,111,112), then -2147483648, then (false,true), then (None,Some(null))
