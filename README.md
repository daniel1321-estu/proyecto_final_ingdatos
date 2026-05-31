# Ingeniería de Datos — Proyecto Semestral
**Julia · Jupyter Notebooks**

---

## Estructura del proyecto

```
proyecto_ingenieria_datos/
├── notebooks/
│   ├── Notebook_01_Manejo_Datos.ipynb          ← CSV, Excel, NPZ, MAT, JLD2
│   ├── Notebook_02_Algebra_Lineal.ipynb        ← SVD, LU, QR, Sparse, Imágenes
│   ├── Notebook_03_Estadistica.ipynb           ← Descriptiva, Hipótesis, Confusión
│   ├── Notebook_08_Grafos.ipynb                ← Red de vuelos, Centralidad, Dijkstra
│   └── Proyecto_Final_Integrativo.ipynb        ← Análisis completo end-to-end
├── data/
│   ├── raw/         ← Datos originales descargados (NO modificar)
│   │   ├── flights/ ← airports.dat, routes.dat (OpenFlights)
│   │   └── images/  ← Imágenes para SVD
│   ├── processed/   ← Datos limpios listos para análisis
│   └── exports/     ← Resultados exportados (CSV, Excel, NPZ, MAT)
├── src/
│   └── utils.jl     ← Funciones utilitarias compartidas
├── scripts/
│   ├── setup.jl     ← Instalar todos los paquetes (ejecutar UNA VEZ)
│   └── download_data.jl ← Descargar todos los datasets
├── reports/
│   ├── reporte_ejecutivo.md
│   └── figures/
└── Project.toml     ← Dependencias del proyecto
```

---

## Inicio rápido

### 1. Instalar Julia
Descargar de https://julialang.org/downloads/ (versión 1.10 LTS recomendada)

O con juliaup:
```
winget install --id Julialang.Juliaup
juliaup add 1.10
```

### 2. Instalar paquetes (solo la primera vez)
```bash
cd proyecto_ingenieria_datos
julia scripts/setup.jl
```

### 3. Descargar datos
```bash
julia scripts/download_data.jl
```

### 4. Abrir notebooks
```bash
jupyter notebook notebooks/
```
O desde VS Code: instalar la extensión **Julia** y **Jupyter**, luego abrir cualquier `.ipynb`.

---

## Notebooks — Guía de estudio

| Notebook | Tema | Paquetes clave | Dataset |
|----------|------|---------------|---------|
| 01 | Manejo de Datos | CSV, DataFrames, XLSX, NPZ, MAT | Old Faithful, Titanic |
| 02 | Álgebra Lineal | LinearAlgebra, SparseArrays | Imagen sintética/real |
| 03 | Estadística | Distributions, HypothesisTests, StatsPlots | Old Faithful, Titanic |
| 08 | Grafos | Graphs, SimpleWeightedGraphs | OpenFlights (USA) |
| Final | Proyecto Integrador | Todos | OpenFlights (global) |

---

## Dataset: OpenFlights
- **Aeropuertos**: 10,000+ aeropuertos de todo el mundo con coordenadas GPS
- **Rutas**: 67,000+ rutas aéreas entre aeropuertos
- **Fuente**: https://openflights.org/data.html (datos públicos y gratuitos)
- **Por qué es ideal**: tiene grafos (rutas), estadística (distribución de conexiones), álgebra lineal (matriz OD) y datos tabulares (atributos de aeropuertos)

---

## Paquetes requeridos

```julia
CSV, DataFrames, XLSX, NPZ, MAT, JLD2,          # Notebook 01
LinearAlgebra, SparseArrays, Images, FileIO,      # Notebook 02
Distributions, HypothesisTests, StatsBase,        # Notebook 03
KernelDensity, StatsPlots, Plots,                 # 03 y otros
Graphs, SimpleWeightedGraphs,                     # Notebook 08
Colors, IJulia                                    # Kernel Jupyter
```

---

## Errores frecuentes y soluciones

| Error | Causa | Solución |
|-------|-------|---------|
| `Package X not found` | Paquete no instalado | Ejecutar `julia scripts/setup.jl` |
| `Kernel not found` | IJulia no instalado | `using IJulia; IJulia.installkernel("Julia")` |
| `FileNotFoundError` | Datos no descargados | Ejecutar `julia scripts/download_data.jl` |
| `MethodError: no method` | Versión de paquete | `using Pkg; Pkg.update()` |
| `Images` error en Windows | ImageMagick faltante | `Pkg.add("ImageMagick")` |

---

*Proyecto desarrollado en Julia — El lenguaje que combina la facilidad de Python con la velocidad de C.*
