//> using scala 3.3
//> using dep org.scalatest::scalatest::3.2.19
// Testing with ScalaTest: Matchers

import org.scalatest.flatspec.AnyFlatSpec
import org.scalatest.matchers.should.Matchers

class RevenueSpec extends AnyFlatSpec, Matchers:
  "Revenue" should "be grouped by city" in {
    val rows = List("Porto" -> 50, "Porto" -> 30, "Lisbon" -> 20)
    rows.groupMapReduce(_._1)(_._2)(_ + _) should contain theSameElementsAs Map("Porto" -> 80, "Lisbon" -> 20)
  }

// Result: 1 passed
