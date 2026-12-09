//> using scala 3.3
// Why Scala for Data Engineering: Catch a missing case at compile time

enum Status:
  case Paid, Cancelled

def label(status: Status): String = status match
  case Status.Paid => "include"
  case Status.Cancelled => "exclude"

println(label(Status.Paid))

// Output: include. The compiler can warn if a new status is not handled.
