//> using scala 3.3
// Functions and Higher-Order Functions: Curry a configuration

def withTax(rate: BigDecimal)(amount: BigDecimal): BigDecimal = amount * (1 + rate)

val standard = withTax(BigDecimal("0.23"))
println(standard(BigDecimal("100")))

// Output: 123.00
