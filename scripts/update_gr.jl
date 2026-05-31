using Pkg

println("Actualizando GR a version reciente (no necesita 7z)...")
Pkg.update("GR")
Pkg.build("GR")

println("Probando GR...")
using GR
println("GR version: $(pkgversion(GR))")
println("GR OK")
