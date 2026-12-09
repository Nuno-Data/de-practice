//> using scala 3.3
// Classes, Objects and Traits: Compose traits

trait Named:
  def name: String
trait Timed:
  def label(milliseconds: Long): String = s"$milliseconds ms"
class Job(val name: String) extends Named, Timed

val job = Job("load")
println(s"${job.name}: ${job.label(25)}")

// Output: load: 25 ms
