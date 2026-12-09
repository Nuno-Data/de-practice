//> using scala 3.3
// Why Scala for Data Engineering: Use a Java library

import java.time.LocalDate

val date = LocalDate.parse("2026-01-31").plusDays(1)
println(date)

// Output: 2026-02-01
