//> using scala 3.3
// Case Classes and Pattern Matching: Regular expressions match the whole text

val Line = raw"(\w+): (\d+)".r
def parse(s: String) = s match
  case Line(k, v) => s"$k=$v"
  case _ => "no match"
println((parse("rows: 10"), parse("total rows: 10")))

// Output: (rows=10,no match)
