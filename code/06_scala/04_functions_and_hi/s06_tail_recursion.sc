//> using scala 3.3
// Functions and Higher-Order Functions: Tail recursion

import scala.annotation.tailrec

@tailrec
def total(values: List[Int], result: Int = 0): Int = values match
  case Nil => result
  case head :: tail => total(tail, result + head)

println(total(List(1, 2, 3)))

// Output: 6
