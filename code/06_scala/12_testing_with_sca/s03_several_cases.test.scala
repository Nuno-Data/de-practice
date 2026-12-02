//> using scala 3.3
//> using dep org.scalatest::scalatest::3.2.19
// Testing with ScalaTest: Several cases

import org.scalatest.funsuite.AnyFunSuite

class ParserSuite extends AnyFunSuite:
  for (input, expected) <- List("1" -> Some(1), "x" -> None, "" -> None) do
    test(s"parses '$input'"):
      assert(input.toIntOption == expected)

// Result: 3 passed
