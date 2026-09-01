ENV["GKSwstype"] = "100"
ENV["MPLBACKEND"] = "Agg"

println("1. Distributions...")
using Distributions
println("OK")

println("2. HypothesisTests...")
using HypothesisTests
println("OK")

println("3. KernelDensity...")
using KernelDensity
println("OK")

println("4. Plots + pyplot()...")
using Plots
pyplot()
println("OK")

println("5. Primer plot...")
p = histogram([1,2,3,4,5], bins=3)
savefig(p, tempname() * ".png")
println("Plot OK")

println("Todo OK en script directo")
