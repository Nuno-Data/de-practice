//> using scala 3.3
// Collections: Traps and lazy evaluation

println((Set(1, -1, 2).map(math.abs).sum, List(1, -1, 2).map(math.abs).sum))
println(List(1, 2, 3).zip(List("a", "b")))
var work = 0
val strict = (1 to 1000).toList.map { x => work += 1; x * 2 }.take(3)
val strictWork = work
work = 0
val lazyResult = (1 to 1000).view.map { x => work += 1; x * 2 }.take(3).toList
println((strictWork, work, strict == lazyResult))

// Output: (3,4), then List((1,a), (2,b)), then (1000,3,true)
