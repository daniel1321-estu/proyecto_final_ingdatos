"""
utils.jl — Funciones utilitarias compartidas entre notebooks.
Cargar con: include("../src/utils.jl")
"""

using Statistics, DataFrames, Printf

# ── Calidad de datos ──────────────────────────────────────────

"""Retorna un DataFrame con el porcentaje de valores faltantes por columna."""
function missing_report(df::DataFrame)
    n = nrow(df)
    cols = names(df)
    missings = [sum(ismissing.(df[!, c])) for c in cols]
    pct = round.(missings ./ n .* 100, digits=2)
    report = DataFrame(
        columna   = cols,
        faltantes = missings,
        porcentaje = pct
    )
    return sort(report, :faltantes, rev=true)
end

"""Imprime un resumen compacto del DataFrame."""
function quick_summary(df::DataFrame)
    println("Dimensiones  : $(nrow(df)) filas × $(ncol(df)) columnas")
    println("Columnas     : $(join(names(df), ", "))")
    println("Tipos        : $(join(string.(eltype.(eachcol(df))), ", "))")
    missing_total = sum(sum(ismissing.(df[!, c])) for c in names(df))
    println("Total NaN/missing: $missing_total")
end

# ── Álgebra lineal ────────────────────────────────────────────

"""Calcula la razón de compresión SVD dado rank k vs tamaño original."""
function compression_ratio(m, n, k)
    original  = m * n
    compressed = k * (m + n + 1)
    return original / compressed
end

"""Reconstruye una matriz desde SVD truncado al rango k."""
function svd_reconstruct(U, S, Vt, k)
    return U[:, 1:k] * Diagonal(S[1:k]) * Vt[1:k, :]
end

"""Varianza explicada acumulada del SVD."""
function explained_variance(S)
    total = sum(S .^ 2)
    cumulative = cumsum(S .^ 2) ./ total
    return cumulative
end

# ── Estadística ───────────────────────────────────────────────

"""Calcula estadísticas descriptivas para un vector numérico."""
function describe_vector(v, name="variable")
    v_clean = collect(skipmissing(v))
    println("── $name ──────────────────────────")
    println("  N       : $(length(v_clean))")
    println("  Media   : $(round(mean(v_clean), digits=4))")
    println("  Mediana : $(round(median(v_clean), digits=4))")
    println("  Std     : $(round(std(v_clean), digits=4))")
    println("  Min     : $(minimum(v_clean))")
    println("  Max     : $(maximum(v_clean))")
    q = quantile(v_clean, [0.25, 0.75])
    println("  Q1/Q3   : $(round(q[1], digits=4)) / $(round(q[2], digits=4))")
end

"""Construye una matriz de confusión binaria y calcula métricas."""
function confusion_matrix(y_true, y_pred; positive=1)
    tp = sum((y_true .== positive) .& (y_pred .== positive))
    tn = sum((y_true .!= positive) .& (y_pred .!= positive))
    fp = sum((y_true .!= positive) .& (y_pred .== positive))
    fn = sum((y_true .== positive) .& (y_pred .!= positive))

    accuracy  = (tp + tn) / length(y_true)
    precision = tp > 0 ? tp / (tp + fp) : 0.0
    recall    = tp > 0 ? tp / (tp + fn) : 0.0
    f1        = (precision + recall) > 0 ? 2 * precision * recall / (precision + recall) : 0.0

    println("Matriz de Confusión")
    println("              Pred +    Pred -")
    println("  Real  +  │  TP=$tp  │  FN=$fn  │")
    println("  Real  -  │  FP=$fp  │  TN=$tn  │")
    println("\nMétricas:")
    println("  Accuracy : $(round(accuracy*100, digits=2))%")
    println("  Precision: $(round(precision*100, digits=2))%")
    println("  Recall   : $(round(recall*100, digits=2))%")
    println("  F1-Score : $(round(f1*100, digits=2))%")

    return Dict("TP"=>tp, "TN"=>tn, "FP"=>fp, "FN"=>fn,
                "accuracy"=>accuracy, "precision"=>precision,
                "recall"=>recall, "f1"=>f1)
end

# ── Grafos ────────────────────────────────────────────────────

"""Imprime las top-k rutas del análisis de grafos."""
function print_top_nodes(centrality_dict, k=10, label="Nodo")
    sorted = sort(collect(centrality_dict), by=x->x[2], rev=true)
    println("Top $k por centralidad:")
    for (i, (node, val)) in enumerate(sorted[1:min(k, length(sorted))])
        @printf "  %2d. %-25s  %.4f\n" i string(node) val
    end
end
