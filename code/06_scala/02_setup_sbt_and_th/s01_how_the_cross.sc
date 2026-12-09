//> using scala 3.3
// Setup, sbt and the REPL: How the cross-version name is built

def artifact(org: String, name: String, scala: String, cross: Boolean): String =
  val binary = if scala.startsWith("3") then "3" else scala.split('.').take(2).mkString(".")
  if cross then s"$org:${name}_$binary" else s"$org:$name"

println(artifact("org.apache.spark", "spark-sql", "2.13.16", true))
println(artifact("org.postgresql", "postgresql", "2.13.16", false))

// Output: org.apache.spark:spark-sql_2.13, then org.postgresql:postgresql
