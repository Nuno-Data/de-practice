//> using scala 3.3
//> using dep org.scalatest::scalatest::3.2.19
// Testing with ScalaTest: Async test

import org.scalatest.funsuite.AsyncFunSuite
import scala.concurrent.Future

class AsyncSuite extends AsyncFunSuite:
  test("returns a value"):
    Future(20 + 30).map(result => assert(result == 50))

// Result: 1 passed
