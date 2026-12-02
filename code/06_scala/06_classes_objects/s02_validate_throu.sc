//> using scala 3.3
// Classes, Objects and Traits: Validate through a companion

final class BatchSize private (val value: Int)
object BatchSize:
  def from(value: Int): Either[String, BatchSize] =
    if value > 0 then Right(new BatchSize(value)) else Left("must be positive")

println(BatchSize.from(10).map(_.value))
println(BatchSize.from(0).map(_.value))

// Output: Right(10), then Left(must be positive)
