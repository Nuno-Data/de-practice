//> using scala 2.13
// Implicits and Givens: The Scala 2 form that you will read in Spark code

trait Show[A] { def show(a: A): String }
object Show { implicit val ints: Show[Int] = (a: Int) => s"#$a" }
implicit class ShowOps[A](private val a: A) { def display(implicit s: Show[A]): String = s.show(a) }
println(7.display)

// Output: #7
