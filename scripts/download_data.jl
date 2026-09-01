"""
download_data.jl — Descarga todos los datasets necesarios para los notebooks.
Ejecutar desde la raíz del proyecto:
    julia scripts/download_data.jl
"""

using Downloads

RAW_DIR = joinpath(@__DIR__, "..", "data", "raw")

function download_file(url, dest, name)
    if isfile(dest)
        println("  [OK] $name ya existe, omitiendo descarga.")
        return
    end
    print("  Descargando $name ... ")
    try
        Downloads.download(url, dest)
        println("✓")
    catch e
        println("✗ Error: $e")
    end
end

println("=" ^ 60)
println("Descargando datasets del proyecto")
println("=" ^ 60)

# ── Old Faithful (geyser) ─────────────────────────────────────
println("\n[1/5] Old Faithful — Géiser (CSV)")
download_file(
    "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/geyser.csv",
    joinpath(RAW_DIR, "geyser.csv"),
    "geyser.csv"
)

# ── Titanic (para clasificación / matriz de confusión) ────────
println("\n[2/5] Titanic — Supervivencia (CSV)")
download_file(
    "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv",
    joinpath(RAW_DIR, "titanic.csv"),
    "titanic.csv"
)

# ── OpenFlights — Aeropuertos ────────────────────────────────
println("\n[3/5] OpenFlights — Aeropuertos (DAT)")
download_file(
    "https://raw.githubusercontent.com/jpatokal/openflights/master/data/airports.dat",
    joinpath(RAW_DIR, "flights", "airports.dat"),
    "airports.dat"
)

# ── OpenFlights — Rutas ──────────────────────────────────────
println("\n[4/5] OpenFlights — Rutas (DAT)")
download_file(
    "https://raw.githubusercontent.com/jpatokal/openflights/master/data/routes.dat",
    joinpath(RAW_DIR, "flights", "routes.dat"),
    "routes.dat"
)

# ── Imagen para SVD (JPEG público) ──────────────────────────
println("\n[5/5] Imagen de prueba — SVD compresión (PNG)")
download_file(
    "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/280px-PNG_transparency_demonstration_1.png",
    joinpath(RAW_DIR, "images", "test_image.png"),
    "test_image.png"
)

println("\n" * "=" ^ 60)
println("✓ Todos los archivos están listos en data/raw/")
println("=" ^ 60)
