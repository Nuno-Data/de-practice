//> using scala 3.3
// Functions and Higher-Order Functions: Accept a function

def transform(values: List[Int], rule: Int => Int): List[Int] =
  values.map(rule)

println(transform(List(1, 2, 3), _ * 10))

// Output: List(10, 20, 30)
