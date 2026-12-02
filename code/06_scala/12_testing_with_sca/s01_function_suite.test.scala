//> using scala 3.3
//> using dep org.scalatest::scalatest::3.2.19
// Testing with ScalaTest: Function suite

import org.scalatest.funsuite.AnyFunSuite

class CleanerSuite extends AnyFunSuite:
  def clean(value: String): String = value.trim.toLowerCase

  test("cleans text"):
    assert(clean(" Porto ") == "porto")

  test("rejects invalid numbers"):
    intercept[NumberFormatException]("bad".toInt)

// Result: 2 passed
