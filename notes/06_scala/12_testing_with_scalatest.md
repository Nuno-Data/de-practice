# Testing with ScalaTest

## Summary

ScalaTest checks behavior through readable suites and assertions. Test **pure transformations, boundaries, failures and reruns** before testing a complete Spark job.

## Key Concepts

| Feature | Purpose |
|---|---|
| AnyFunSuite | Simple named tests |
| AnyFlatSpec | Behavior descriptions |
| Matchers | Readable assertions |
| intercept | Check exceptions |
| BeforeAndAfterEach | Setup and cleanup |
| Async suites | Test Futures |

- Share expensive test resources carefully
- Compare Spark rows without relying on unspecified order

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Integration environment | Dedicated test account or resources | Dedicated test project |
| CI | CodeBuild | Cloud Build |
| Spark integration test | EMR or Glue test job | Managed Service for Apache Spark test job |

## Examples

**Function suite**

```scala
import org.scalatest.funsuite.AnyFunSuite

class CleanerSuite extends AnyFunSuite:
  def clean(value: String): String = value.trim.toLowerCase

  test("cleans text"):
    assert(clean(" Porto ") == "porto")

  test("rejects invalid numbers"):
    intercept[NumberFormatException]("bad".toInt)
```

**Result:** 2 passed

**Matchers**

```scala
import org.scalatest.flatspec.AnyFlatSpec
import org.scalatest.matchers.should.Matchers

class RevenueSpec extends AnyFlatSpec, Matchers:
  "Revenue" should "be grouped by city" in {
    val rows = List("Porto" -> 50, "Porto" -> 30, "Lisbon" -> 20)
    rows.groupMapReduce(_._1)(_._2)(_ + _) should contain theSameElementsAs Map("Porto" -> 80, "Lisbon" -> 20)
  }
```

**Result:** 1 passed

**Several cases**

```scala
import org.scalatest.funsuite.AnyFunSuite

class ParserSuite extends AnyFunSuite:
  for (input, expected) <- List("1" -> Some(1), "x" -> None, "" -> None) do
    test(s"parses '$input'"):
      assert(input.toIntOption == expected)
```

**Result:** 3 passed

**Async test**

```scala
import org.scalatest.funsuite.AsyncFunSuite
import scala.concurrent.Future

class AsyncSuite extends AsyncFunSuite:
  test("returns a value"):
    Future(20 + 30).map(result => assert(result == 50))
```

**Result:** 1 passed

**Test idempotency**

```scala
import org.scalatest.funsuite.AnyFunSuite

class LoadSuite extends AnyFunSuite:
  def load(target: Map[Int, String], rows: List[(Int, String)]): Map[Int, String] = target ++ rows

  test("loading twice has the same result"):
    val rows = List(1 -> "Porto")
    val once = load(Map.empty, rows)
    assert(load(once, rows) == once)
```

**Result:** 1 passed

**Run tests**

```text
scala-cli test .
sbt test
sbt "testOnly *LoadSuite"
```

## Common Pitfalls

- Testing framework behavior instead of business rules
- Depending on row order without sorting
- Starting Spark for every small pure test
- Ignoring failures, empty data and reruns

## Interview Questions

**1. What should be unit tested?**

Pure rules, boundaries and failure handling.

**2. How do you compare unordered results?**

Sort deterministically or compare collections while preserving required duplicate counts.

**3. How do you test a Future?**

Return it from an async suite rather than blocking.

## Links

- Unit and Integration Testing for Pipelines
- Testing and Linting in CI
