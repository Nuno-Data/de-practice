//> using scala 3.3
// Classes, Objects and Traits: Depend on an interface

trait Writer:
  def write(rows: List[String]): Int

class MemoryWriter extends Writer:
  private var stored = List.empty[String]
  def write(rows: List[String]): Int =
    stored = stored ++ rows
    rows.size
  def count: Int = stored.size

class Pipeline(writer: Writer):
  def run(rows: List[String]): Int = writer.write(rows.filter(_.nonEmpty))

val writer = MemoryWriter()
println(Pipeline(writer).run(List("a", "", "b")))
println(writer.count)

// Output: 2, then 2
