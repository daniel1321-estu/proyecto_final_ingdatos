using Base.Threads
using Distributed
using Plots

# Cálculos pesados para notar la diferencia de rendimiento
function sumatoria(n)
    s = 0.0
    for i in 1:n
        s += sin(i) * cos(i) + sqrt(i)
    end
    return s
end

# Versión hilos (Multihilo)
function sumatoria_hilos(n)
    n_hilos = nthreads()
    sums = zeros(Float64, n_hilos)
    chunk_size = div(n, n_hilos)
    
    @threads for t in 1:n_hilos
        start_idx = (t-1) * chunk_size + 1
        end_idx = t == n_hilos ? n : t * chunk_size
        local_s = 0.0
        for i in start_idx:end_idx
            local_s += sin(i) * cos(i) + sqrt(i)
        end
        sums[t] = local_s
    end
    return sum(sums)
end

function correr_benchmark()
    N = 10_000_000 # 10 Millones
    println("Iniciando benchmark para N = $N...")
    
    # 1. Secuencial
    println("Ejecutando Secuencial...")
    sumatoria(100) # warmup
    t_seq = @elapsed sumatoria(N)
    
    # 2. Hilos (Threads)
    num_hilos = nthreads()
    println("Ejecutando hilos ($num_hilos hilos)...")
    sumatoria_hilos(100) # warmup
    t_hilos = @elapsed sumatoria_hilos(N)
    
    # 3. Procesos (Distributed)
    if nworkers() == 1
        println("Agregando 4 procesos trabajadores...")
        addprocs(4)
    end
    num_procs = nworkers()
    println("Ejecutando Distributed ($num_procs procesos)...")
    
    # Warmup distributed
    @distributed (+) for i in 1:100
        sin(i) * cos(i) + sqrt(i)
    end
    
    t_dist = @elapsed begin
        res_dist = @distributed (+) for i in 1:N
            sin(i) * cos(i) + sqrt(i)
        end
    end
    
    # Resultados
    configuraciones = ["Secuencial", "hilos ($num_hilos)", "Distributed ($num_procs)"]
    tiempos = [t_seq, t_hilos, t_dist]
    
    println("\nResultados:")
    for (conf, t) in zip(configuraciones, tiempos)
        println("- $conf: $(round(t, digits=6)) segundos")
    end
    
    # Graficación
    p = bar(configuraciones, tiempos, 
            title="Benchmark Julia: Sumatoria Pesada (N=10M)",
            ylabel="Tiempo (segundos)",
            legend=false,
            color=[:blue, :green, :orange],
            formatter=:plain)
    
    output_file = "benchmark_sumatoria.png"
    savefig(p, output_file)
    println("\nGráfica guardada como $output_file")
end

correr_benchmark()
