import json, os, sys

# Forzar UTF-8 en stdout
sys.stdout.reconfigure(encoding='utf-8')

base = r"c:\Users\danie\proyecto_ingenieria_datos\notebooks"
bad_refs = ["Old Faithful", "geyser", "Titanic", "titanic", "seaborn", "waiting", "eruption", "faithful"]

for nb in sorted(os.listdir(base)):
    if not nb.endswith(".ipynb"):
        continue
    with open(os.path.join(base, nb), encoding="utf-8") as f:
        data = json.load(f)

    print(f"\n{'='*60}")
    print(f"NOTEBOOK: {nb} | {len(data['cells'])} celdas")
    print("="*60)

    issues = []
    for i, cell in enumerate(data["cells"]):
        src = "".join(cell.get("source", ""))
        cid = cell.get("id", str(i))
        ctype = cell["cell_type"]

        # Buscar referencias incorrectas
        for bad in bad_refs:
            if bad.lower() in src.lower():
                issues.append(f"  [!] Celda {i+1} ({ctype}) id={cid}: referencia a '{bad}'")

        # Mostrar resumen de celdas markdown
        if ctype == "markdown" and len(src) > 30:
            first_line = src.split('\n')[0][:80]
            print(f"  MD {i+1} [{cid}]: {first_line}")

    if issues:
        print(f"\n  *** PROBLEMAS ***")
        for issue in issues:
            print(issue)
    else:
        print("  (sin referencias invalidas)")
