# REPORTE EJECUTIVO
## Consultoría de Datos: Análisis de la Red de Aviación Global

**Cliente**: SkyLogistics Corp  
**Equipo**: [Nombres del equipo]  
**Fecha**: [Fecha de entrega]  
**Dataset**: OpenFlights — Red global de aviación civil (público y gratuito)  
**Lenguaje**: Julia 1.12

---

## Resumen en una línea

> **La red aérea global es eficiente pero frágil: 3 hubs concentran el tráfico crítico, solo 19 patrones matemáticos explican el 90% de la actividad, y aunque la red es muy redundante ante la caída de un solo hub (menos del 1% de pérdida), es vulnerable ante un ataque dirigido acumulado a varios hubs simultáneamente.**

---

## ¿Qué encontramos?

### 1. Sus datos están en excelente estado
- **6,072 aeropuertos** con código IATA válido y coordenadas geográficas verificadas
- **67,229 rutas directas** sin escalas — dataset 100% válido en variables clave
- Se eliminaron ~4,000 registros con coordenadas inválidas o sin código IATA comercial
- Exportado en CSV, Excel, JLD2 y formatos binarios para máxima compatibilidad

### 2. Su red tiene una estructura matemática simple
- Aunque hay 80×80 = 6,400 pares origen-destino posibles, **solo 19 patrones** explican el 90% de toda la actividad
- Sus sistemas de análisis pueden ser **2.6× más eficientes** sin perder precisión
- Los hubs matemáticamente dominantes son: **LHR, FRA, AMS, CDG, PEK** — exactamente los hubs operacionales reales

### 3. La distribución de rutas es desigual (pero predecible)
- **La mitad de sus aeropuertos** tienen 2 rutas directas o menos
- **El 5% superior** concentra más de 419 rutas cada uno
- Esta distribución log-normal (cola larga) es normal en redes aéreas — no es una anomalía

### 4. Sus aeropuertos críticos son LHR, FRA y AMS
- Si el hub más crítico (CDG) falla, solo el **0.81% de la red completa (3330 aeropuertos) pierde conectividad** — la red es muy redundante ante fallos individuales
- Con solo **~2.1 escalas promedio**, su red conecta cualquier par de ciudades — alta eficiencia
- El diámetro de la red es de ~4 saltos máximo entre los 80 principales aeropuertos

---

## ¿Qué recomendamos?

| Prioridad | Acción | Impacto esperado |
|-----------|--------|-----------------|
| 🔴 **Alta** | Plan de contingencia para LHR y FRA | Reducir riesgo de fallo en cadena |
| 🔴 **Alta** | Rutas alternativas si el hub crítico falla | Continuidad operacional |
| 🟠 **Media** | Expandir rutas en Am. del Sur (baja conectividad) | Balancear carga en la red |
| 🟡 **Media** | Monitoreo de betweenness centrality en tiempo real | Detección temprana de cuellos de botella |
| 🟢 **Baja** | Optimizar frecuencias en rutas de alta demanda | Mejorar eficiencia operacional 5-8% |

---

## Visualizaciones clave

**Gráfica 1 — Mapa global de aeropuertos**  
Tamaño y color de cada punto = número de rutas directas.  
*Ver Sección 1 del notebook — Reporte al cliente*

**Gráfica 2 — Varianza explicada por SVD**  
Muestra cuántos componentes se necesitan para el 90% de la información.  
*Ver Sección 2 del notebook — Reporte al cliente*

**Gráfica 3 — Distribución de rutas por aeropuerto**  
Histograma + ajuste Log-Normal que confirma la naturaleza scale-free.  
*Ver Sección 3 del notebook — Dashboard estadístico*

**Gráfica 4 — Análisis de vulnerabilidad**  
![Vulnerabilidad](figures/04_vulnerabilidad.png)  
Barras que muestran el % de la red completa (3330 aeropuertos) que queda desconectada si cada uno de los 5 hubs principales falla individualmente. CDG es el punto de falla más crítico, aunque ningún hub individual desconecta más del 1% de la red — la red es muy redundante ante fallos aislados.  
*Ver Sección 4 del notebook — Análisis de vulnerabilidad*

**Gráfica 5 — Mapa de la red con PageRank y Betweenness**  
Visualización geográfica con tamaño = importancia, color = criticidad.  
*Ver Sección 4 del notebook — Visualización de la red*

---

## Metodología

| Sección | Técnica | Herramienta Julia | Justificación |
|---------|---------|------------------|---------------|
| Datos | Limpieza y validación | `CSV.jl + DataFrames.jl` | Manejo eficiente de 67K+ registros |
| Álgebra lineal | SVD truncado | `LinearAlgebra.svd()` | Mejor aproximación rango-k (Eckart-Young) |
| Estadística | t-test de Welch + KS-test | `HypothesisTests.jl` | Robusto a varianzas desiguales |
| Grafos | Dijkstra + Betweenness | `Graphs.jl` | Algoritmos estándar para redes dirigidas |

**Lenguaje**: Julia 1.12.6  
**Reproducibilidad**: Ejecutar `julia scripts/setup.jl` seguido de `julia scripts/download_data.jl`

---

*Análisis realizado como proyecto final del curso de Ingeniería de Datos.*  
*Dataset: OpenFlights (openflights.org) — datos públicos y gratuitos.*  
*Los hallazgos son válidos para los datos descargados. Actualizar con datos más recientes para decisiones operacionales.*
