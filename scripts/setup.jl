"""
setup.jl — Instala todos los paquetes del proyecto en el entorno local.
Ejecutar UNA SOLA VEZ desde la raíz del proyecto:
    julia --project=. scripts/setup.jl
"""

using Pkg

println("=" ^ 60)
println("SETUP: Ingeniería de Datos — Julia $(VERSION)")
println("=" ^ 60)

# Paquetes de terceros (no stdlib)
packages = [
    "CSV",
    "DataFrames",
    "Distributions",
    "FileIO",
    "Graphs",
    "GraphPlot",
    "HypothesisTests",
    "HTTP",
    "Images",
    "ImageIO",
    "ImageMagick",
    "JLD2",
    "KernelDensity",
    "MAT",
    "NPZ",
    "Plots",
    "StatsBase",
    "StatsPlots",
    "XLSX",
    "SimpleWeightedGraphs",
    "Colors",
    "Compose",
    "Cairo",
    "IJulia",
]

println("\nInstalando $(length(packages)) paquetes en el entorno del proyecto...\n")
Pkg.add(packages)
Pkg.resolve()

println("\n" * "=" ^ 60)
println("Instalando kernel Julia para Jupyter...")
println("=" ^ 60)
using IJulia
IJulia.installkernel("Julia $(VERSION)")

println("\nSetup completo.")
println("Para abrir los notebooks: jupyter notebook notebooks/")
