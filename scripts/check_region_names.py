import json, os

base = r"c:\Users\danie\proyecto_ingenieria_datos\notebooks"
bad  = ['"Am. Sur"', '"Am. Norte"', '"Am. North"', '"America Sur"', '"America Norte"']

for nb_file in sorted(os.listdir(base)):
    if not nb_file.endswith(".ipynb"): continue
    with open(os.path.join(base, nb_file), encoding="utf-8") as f:
        data = json.load(f)
    for i, cell in enumerate(data["cells"]):
        if cell["cell_type"] != "code": continue
        src = cell.get("source","")
        if isinstance(src, list): src = "".join(src)
        for ln, line in enumerate(src.split("\n"),1):
            for bad_name in bad:
                if bad_name in line:
                    cid = cell.get("id", str(i))
                    print(f"{nb_file} | celda {i+1} id={cid} L{ln}: {line.strip()}")
