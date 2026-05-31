ENV["GKSwstype"] = "100"

# Agregar el bin de GR al PATH para que cargue las DLLs dependientes
gr_bin = joinpath(homedir(), ".julia", "packages", "GR", "cRdXQ", "deps", "gr", "bin")
if isdir(gr_bin)
    ENV["PATH"] = gr_bin * ";" * get(ENV, "PATH", "")
    println("GR bin en PATH: OK")
end

println("Cargando Plots...")
using Plots

println("Activando backend GR...")
gr()

println("Generando grafica...")
p = plot([1,2,3], [4,5,6], title="Test GR backend")
savefig(p, "test_gr_output.png")

println("GR funciona correctamente!")
