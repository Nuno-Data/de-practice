//> using scala 3.3
// Implicits and Givens: Contextual configuration

case class Settings(batchSize: Int)
def load(rows: List[Int])(using settings: Settings): Int =
  rows.grouped(settings.batchSize).size

given Settings = Settings(2)
println(load(List(1, 2, 3)))

// Output: 2
