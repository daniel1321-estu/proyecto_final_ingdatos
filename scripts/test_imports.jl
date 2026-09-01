ENV["GKSwstype"] = "100"
ENV["MPLBACKEND"] = "Agg"

println("Cargando CSV...")
using CSV
println("OK CSV")

println("Cargando DataFrames...")
using DataFrames
println("OK DataFrames")

println("Cargando Statistics, StatsBase...")
using Statistics, StatsBase
println("OK Statistics, StatsBase")

println("Cargando Distributions...")
using Distributions
println("OK Distributions")

println("Cargando HypothesisTests...")
using HypothesisTests
println("OK HypothesisTests")

println("Cargando KernelDensity...")
using KernelDensity
println("OK KernelDensity")

println("Cargando Plots...")
using Plots
println("OK Plots")

println("Cargando StatsPlots...")
using StatsPlots
println("OK StatsPlots")

println("Llamando pyplot()...")
pyplot()
println("OK pyplot()")

println("Todas las librerias OK")
