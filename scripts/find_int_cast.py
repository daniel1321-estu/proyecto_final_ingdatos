import json, os, re

base = r"c:\Users\danie\proyecto_ingenieria_datos\notebooks"

pattern = re.compile(r'\bInt\((?!zeros|ones|nrow|ncol|length|size|count|sum|round|parse|floor|ceil|trunc|abs)')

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
            if pattern.search(line):
                cid = cell.get("id", str(i))
                found.append(f"  celda {i+1} (id={cid}) L{ln}: {line.strip()}")
    if found:
        print(f"\n{nb_file}:")
        for f in found:
            print(f)
