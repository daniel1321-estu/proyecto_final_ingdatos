using Pkg
Pkg.add("PyPlot")
using PyPlot
println("PyPlot instalado correctamente.")
println("Backend matplotlib: $(PyPlot.matplotlib.__version__)")
