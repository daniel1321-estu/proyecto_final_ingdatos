# Simula exactamente lo que ejecuta la primera celda de NB03 en IJulia
using CSV, DataFrames, Statistics, StatsBase
using Distributions, HypothesisTests, KernelDensity
using Plots
using JLD2, Printf, LinearAlgebra

pyplot()

PROJECT_ROOT  = abspath(joinpath(@__DIR__, ".."))
PROCESSED_DIR = joinpath(PROJECT_ROOT, "data", "processed")

include(joinpath(PROJECT_ROOT, "src", "utils.jl"))
println("Celda 1 OK")

# Simula celda 2: cargar datos
jld2_path = joinpath(PROCESSED_DIR, "openflights.jld2")
if isfile(jld2_path)
    data = JLD2.load(jld2_path)
    apts        = data["airports"]
    routes      = data["routes"]
    apts_enrich = data["airports_enriched"]
    println("Celda 2 OK — $(nrow(apts)) aeropuertos, $(nrow(routes)) rutas")
else
    println("JLD2 no encontrado — ejecutar NB01 primero")
end

# Simula celda 3: estadisticas
rutas_vec = Float64.(apts_enrich.n_rutas_total)
describe_vector(rutas_vec, "rutas por aeropuerto")
println("Celda 3 OK")

# Simula celda 4: histogram
p = histogram(rutas_vec, bins=30, normalize=:pdf,
    title="Test histogram", xlabel="Rutas", ylabel="Densidad")
savefig(p, joinpath(PROCESSED_DIR, "test_nb03_plot.png"))
println("Celda 4 OK — grafica guardada")

println("\nTodo NB03 funcionaria correctamente en Jupyter interactivo.")
