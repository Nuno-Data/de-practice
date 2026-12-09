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

## Deep Dive

**The same principles, stronger tools**

Good tests are small, deterministic and clear about the expected behavior. Scala adds a compiler that already excludes many errors: you do not need tests that a field exists. Spend tests on rules, boundaries, errors and integration.

**Styles**

ScalaTest offers FunSuite, FlatSpec, WordSpec and others. They differ in form only. Choose one for the project. AnyFunSuite with plain test("...") is close to other languages and easy to read. Teams that mix styles gain nothing.

**assert and matchers**

assert(a == b) shows both values on failure, thanks to a macro. Matchers such as result should contain theSameElementsAs expected read well and ignore order. For doubles use a tolerance. Pick a small set and keep to it.

**Exceptions and errors**

intercept[IllegalArgumentException] { ... } returns the exception so that you can check its message. For Either and Option check the value: assert(parse("x") == Left(...)). Testing the error path is at least as important as the good path in data code.

**Fixtures**

Create data within the test by small builder functions with defaults: order(total = 10). Use beforeEach for resets, and the loan pattern for resources: a method that opens, gives to the test and closes in finally. Avoid vars shared by tests, as suites may run in parallel.

**Property-based testing**

Instead of examples, state a rule that must hold for all inputs, and let the tool generate them: reversing twice gives the original, deduplication is idempotent, parsing a printed value gives the value. When a rule fails, the tool shrinks the input to a small counterexample. For parsers and aggregations it finds cases you would never write.

**Testing Spark code**

Put transformations in functions from DataFrame to DataFrame. Create one local SparkSession for all suites, with few shuffle partitions, because the default of 200 makes small tests slow. Build small inputs with explicit schemas. Compare results independent of order, and the schema as well. Stop the session at the end. Do not test that Spark works. Test your rules: duplicates, nulls, late rows, skewed or empty input.

**Local mode hides problems**

Driver and executor are in one JVM, so serialization and shared state errors may not appear as they would on a cluster. File systems and permissions differ. Keep some integration tests on the real platform.

**Async tests**

AsyncFunSuite lets a test return a Future. Avoid sleep. Use eventually only with clear limits.

**Test doubles**

Pass traits into classes, and write small fakes. Mocking libraries are useful for verifying interactions with something external, but tests full of expectations break on every refactoring.

**What else to run**

A test in the build for the final JAR, warnings as errors, formatting, coverage as a hint, and contract tests for schemas. In CI publish the report, so that failures are visible without reading logs.

**Idempotence as a property, with a fake writer**

```scala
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
```

**Result:** 2 tests pass, the first one with 200 generated inputs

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

## Interview Answers in Depth

**How do you test a Spark job in Scala?**

**Strong answer:** I separate reading and writing from transformations, test these with a local session and small typed inputs, compare schema and unordered rows, cover nulls, duplicates and empty input, and run a few integration tests with real storage. I also test a rerun.

**Follow-up: the tests take ten minutes. What do you do?** Share the session, lower shuffle partitions, use smaller data, avoid collecting repeatedly, and move pure logic out of Spark.

**What is property-based testing?**

**Strong answer:** I define invariants and the tool generates many inputs and shrinks failures. Examples are idempotence, order independence, round trips and conservation of totals. It complements examples.

**Trap:** recalculating the expected value with the code under test.

**What do you mock?**

**Strong answer:** External boundaries through traits, preferably with small fakes. I do not mock data structures or the logic being tested.

## Links

- Unit and Integration Testing for Pipelines
- Testing and Linting in CI
