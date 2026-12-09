//> using scala 3.3
//> using dep org.scalatest::scalatest::3.2.19
// Testing with ScalaTest: Idempotence as a property, with a fake writer

import org.scalatest.funsuite.AnyFunSuite
import scala.util.Random

case class Row(id: Int, version: Int)
def latest(rows: Seq[Row]): Set[Row] = rows.groupBy(_.id).values.map(_.maxBy(_.version)).toSet

class LatestTest extends AnyFunSuite:
  test("running twice, or in another order, gives the same result") {
    val rnd = Random(1)
    for _ <- 1 to 200 do
      val rows = Seq.fill(rnd.nextInt(20))(Row(rnd.nextInt(5), rnd.nextInt(9)))
      assert(latest(latest(rows).toSeq) == latest(rows))
      assert(latest(rnd.shuffle(rows)) == latest(rows))
  }

  test("empty input gives an empty result") {
    assert(latest(Seq.empty).isEmpty)
  }

// Result: 2 tests pass, the first one with 200 generated inputs
