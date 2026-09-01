import json, os

base = r"c:\Users\danie\proyecto_ingenieria_datos\notebooks"

for nb_file in sorted(os.listdir(base)):
    if not nb_file.endswith(".ipynb"):
        continue
    with open(os.path.join(base, nb_file), encoding="utf-8") as f:
        data = json.load(f)
    for i, cell in enumerate(data["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = cell.get("source", "")
        if isinstance(src, list):
            src = "".join(src)
        if ".= missing" in src:
            cid = cell.get("id", str(i))
            print(f"\n{nb_file} | celda {i+1} id={cid}")
            for ln, line in enumerate(src.split("\n"), 1):
                if "missing" in line:
                    print(f"   L{ln}: {line.rstrip()}")
