import json, os

notebooks = [
    "Notebook_02_Algebra_Lineal",
    "Notebook_03_Estadistica",
    "Notebook_08_Grafos",
    "Proyecto_Final_Integrativo",
]

base = r"c:\Users\danie\proyecto_ingenieria_datos\notebooks"

for nb in notebooks:
    path = os.path.join(base, nb + ".ipynb")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    errors = []
    executed = 0
    for i, cell in enumerate(data["cells"]):
        if cell["cell_type"] != "code":
            continue
        ec = cell.get("execution_count")
        if ec is not None:
            executed += 1
        for output in cell.get("outputs", []):
            if output.get("output_type") == "error":
                cid = cell.get("id", str(i))
                ename = output.get("ename", "?")
                evalue = output.get("evalue", "")[:100]
                errors.append(f"  Celda {i+1} (id={cid}): {ename}: {evalue}")

    total_code = sum(1 for c in data["cells"] if c["cell_type"] == "code")
    status = "OK" if not errors else f"{len(errors)} ERROR(ES)"
    print(f"\n{'='*55}")
    print(f"{nb}: {status} | {executed}/{total_code} celdas ejecutadas")
    for e in errors:
        print(e)
