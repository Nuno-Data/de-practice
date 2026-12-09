//> using scala 3.3
// Case Classes and Pattern Matching: Match lists

def first(values: List[Int]): String = values match
  case Nil => "empty"
  case one :: Nil => s"one: $one"
  case first :: _ => s"first: $first"

println(first(List(10, 20)))

// Output: first: 10
