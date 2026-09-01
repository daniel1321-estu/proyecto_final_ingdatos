let gr_bin = joinpath(homedir(), ".julia", "packages", "GR", "cRdXQ", "deps", "gr", "bin")
    isdir(gr_bin) && (ENV["PATH"] = gr_bin * ";" * get(ENV, "PATH", ""))
end
ENV["GKSwstype"] = "100"

using CSV, DataFrames, Statistics
using Graphs, Plots, Printf

gr()

PROJECT_ROOT  = abspath(joinpath(@__DIR__, ".."))
RAW_DIR       = joinpath(PROJECT_ROOT, "data", "raw", "flights")
FIGURES_DIR   = joinpath(PROJECT_ROOT, "reports", "figures")

apts_raw = CSV.read(joinpath(RAW_DIR,"airports.dat"), DataFrame; header=[:airport_id,:name,:city,:country,:iata,:icao,:lat,:lon,:altitude,:tz_offset,:dst,:tz_name,:type,:source], missingstring="\\N", ntasks=1)
routes_raw = CSV.read(joinpath(RAW_DIR,"routes.dat"),  DataFrame; header=[:airline,:airline_id,:src_iata,:src_id,:dst_iata,:dst_id,:codeshare,:stops,:equipment], missingstring="\\N", ntasks=1)

apts = filter(apts_raw) do r
    !ismissing(r.iata) && length(string(r.iata))==3 && !ismissing(r.lat) && !ismissing(r.lon)
end
routes = filter(routes_raw) do r
    !ismissing(r.src_id) && !ismissing(r.dst_id) && !ismissing(r.stops) && r.stops==0
end
routes = transform(routes,
    :src_id => ByRow(x->parse(Int,string(x))) => :src_id,
    :dst_id => ByRow(x->parse(Int,string(x))) => :dst_id
)

# ── Top-80 hubs, igual que el notebook, para identificar los mismos 5 hubs ──
deg_map = Dict{Int,Int}()
for r in eachrow(routes)
    deg_map[r.src_id] = get(deg_map,r.src_id,0)+1
    deg_map[r.dst_id] = get(deg_map,r.dst_id,0)+1
end
N_od = 80
top_ids = sort(collect(keys(deg_map)),by=k->deg_map[k],rev=true)[1:N_od]
top_set = Set(top_ids)
id_map  = Dict(id=>i for (i,id) in enumerate(top_ids))
N = length(top_ids)

node_labels = String[]
for i in 1:N
    r = filter(x->x.airport_id==top_ids[i], apts)
    push!(node_labels, nrow(r)>0 ? string(r.iata[1]) : "APT$(top_ids[i])")
end

G = SimpleDiGraph(N)
for r in eachrow(routes)
    r.src_id in top_set && r.dst_id in top_set &&
        add_edge!(G, id_map[r.src_id], id_map[r.dst_id])
end
total_deg = indegree(G) .+ outdegree(G)
hub_rank  = sortperm(total_deg, rev=true)

# ── Vulnerabilidad sobre la RED COMPLETA (no solo el subgrafo de hubs) ──
all_ids_full = sort(unique(vcat(routes.src_id, routes.dst_id)))
id_map_full  = Dict(id => i for (i, id) in enumerate(all_ids_full))
N_full       = length(all_ids_full)

G_full = SimpleDiGraph(N_full)
for r in eachrow(routes)
    add_edge!(G_full, id_map_full[r.src_id], id_map_full[r.dst_id])
end

println("ANALISIS DE VULNERABILIDAD (red completa: $N_full aeropuertos)")

vuln = []
for ri in 1:5
    hub_apt_id = top_ids[hub_rank[ri]]
    hub_node   = id_map_full[hub_apt_id]
    rem        = [v for v in 1:N_full if v != hub_node]
    nmap       = Dict(old => new for (new, old) in enumerate(rem))
    G2         = SimpleDiGraph(N_full - 1)
    for e in edges(G_full)
        (src(e) == hub_node || dst(e) == hub_node) && continue
        add_edge!(G2, nmap[src(e)], nmap[dst(e)])
    end
    comps = weakly_connected_components(G2)
    giant = maximum(length.(comps))
    pct   = round((1 - giant / (N_full - 1)) * 100, digits=2)
    lbl   = node_labels[hub_rank[ri]]
    push!(vuln, (lbl, giant, N_full - 1, pct))
    @printf "  Eliminar %-5s: %.2f%% de la red desconectada\n" lbl pct
end

# ── Grafica (misma logica que la celda pf-s4-report del notebook) ──
hub_names   = [v[1] for v in vuln]
pct_perdida = [v[4] for v in vuln]
colores_vuln = [:darkred, :red, :orangered, :orange, :gold]
y_top = max(pct_perdida...) * 1.3 + 0.3

p_vuln = plot(
    xticks      = (1:5, hub_names),
    legend      = false,
    ylabel      = "% de la red que pierde conectividad",
    xlabel      = "Aeropuerto eliminado",
    title       = "Analisis de Vulnerabilidad — Que pasa si un hub falla?\n(% de la red completa desconectada al eliminar cada hub)",
    titlefontsize = 9,
    ylims       = (0, y_top),
    xlims       = (0.5, 5.5),
    size        = (800, 500)
)
for (i, (p, c)) in enumerate(zip(pct_perdida, colores_vuln))
    bar!([i], [p], color=c, label="")
end
for (i, p) in enumerate(pct_perdida)
    annotate!(i, p + y_top * 0.04, text("$(p)%", 9, :black, :center))
end

savefig(p_vuln, joinpath(FIGURES_DIR, "04_vulnerabilidad.png"))
println("Grafica regenerada: reports/figures/04_vulnerabilidad.png")
