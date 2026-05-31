import json, os

base = r"c:\Users\danie\proyecto_ingenieria_datos\notebooks"

for nb_file in sorted(os.listdir(base)):
    if not nb_file.endswith(".ipynb"):
        continue
    with open(os.path.join(base, nb_file), encoding="utf-8") as f:
        data = json.load(f)
    found = []
    for i, cell in enumerate(data["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = cell.get("source", "")
        if isinstance(src, list):
            src = "".join(src)
        for ln, line in enumerate(src.split("\n"), 1):
            if ".mu" in line or ".sigma" in line or ".mu " in line:
                cid = cell.get("id", str(i))
                found.append(f"  celda {i+1} id={cid} L{ln}: {line.strip()}")
    if found:
        print(f"\n{nb_file}:")
        for f in found:
            print(f)
