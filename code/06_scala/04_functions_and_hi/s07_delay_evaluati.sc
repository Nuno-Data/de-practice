//> using scala 3.3
// Functions and Higher-Order Functions: Delay evaluation

def whenEnabled(enabled: Boolean)(work: => String): String =
  if enabled then work else "skipped"

println(whenEnabled(false)(throw RuntimeException("not called")))

// Output: skipped
