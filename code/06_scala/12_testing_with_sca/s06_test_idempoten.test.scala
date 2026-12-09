//> using scala 3.3
//> using dep org.scalatest::scalatest::3.2.19
// Testing with ScalaTest: Test idempotency

import org.scalatest.funsuite.AnyFunSuite

class LoadSuite extends AnyFunSuite:
  def load(target: Map[Int, String], rows: List[(Int, String)]): Map[Int, String] = target ++ rows

  test("loading twice has the same result"):
    val rows = List(1 -> "Porto")
    val once = load(Map.empty, rows)
    assert(load(once, rows) == once)

// Result: 1 passed
