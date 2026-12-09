//> using scala 3.3
// For Comprehensions: The manual translation is equal

val xs = List(1, 2); def ys(a: Int) = List(a - 1, a * 10)
val sugar = for { a <- xs; b <- ys(a); if b > 0 } yield a + b
val plain = xs.flatMap(a => ys(a).withFilter(_ > 0).map(b => a + b))
println((sugar, sugar == plain))

// Output: (List(11, 3, 22),true)
