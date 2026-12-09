//> using scala 3.3
// Classes, Objects and Traits: Order of traits

trait Writer { def write(s: String): String = s"write($s)" }
trait Logged extends Writer { override def write(s: String) = s"log(${super.write(s)})" }
trait Retried extends Writer { override def write(s: String) = s"retry(${super.write(s)})" }
println((new Writer with Logged with Retried).write("x"))
println((new Writer with Retried with Logged).write("x"))

// Output: retry(log(write(x))), then log(retry(write(x)))
