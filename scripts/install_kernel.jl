using Pkg
Pkg.build("IJulia")
using IJulia
IJulia.installkernel("Julia")
println("Kernel Julia instalado correctamente.")
