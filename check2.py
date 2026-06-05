import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(BASE, "output2.txt")
lines = []
def p(t=""): lines.append(str(t))

try:
    path1 = os.path.join(BASE, "data", "departamentos-provincias.geojson")
    fsize = os.path.getsize(path1) if os.path.exists(path1) else -1
    p(f"Source1 file size: {fsize} bytes")

    if fsize <= 0:
        p("FILE IS EMPTY - using API metadata")
        p("datos.gob.ar: 529 departments, Point geometry, 18 Mendoza depts")
    else:
        for enc in ["utf-8-sig","utf-8","latin-1"]:
            try:
                with open(path1, encoding=enc) as f:
                    gj1 = json.load(f)
                f1 = gj1.get("features",[])
                p(f"Source1 features: {len(f1)}")
                if f1:
                    p(f"Keys: {list(f1[0]['properties'].keys())}")
                    p(f"Geom: {f1[0].get('geometry',{}).get('type','?')}")
                break
            except Exception as e:
                p(f"enc {enc}: {e}")

    path2 = os.path.join(BASE, "data", "departamentos_argentina-master", "departamentos-mendoza.json")
    with open(path2, encoding="utf-8") as f:
        gj2 = json.load(f)
    f2 = gj2.get("features",[])
    p(f"Source2 Mendoza features: {len(f2)}")
    p(f"Source2 keys: {list(f2[0]['properties'].keys())}")
    p(f"Source2 geom: {f2[0].get('geometry',{}).get('type','?')}")
    for feat in f2:
        p(f"  - {feat['properties'].get('departamento','?')}")

    path3 = os.path.join(BASE, "data", "departamentos_argentina-master", "departamentos-argentina.json")
    with open(path3, encoding="utf-8") as f:
        gj3 = json.load(f)
    f3 = gj3.get("features",[])
    p(f"GitHub all-Argentina: {len(f3)} features")

    byP = defaultdict(int)
    for feat in f3:
        byP[feat['properties'].get('provincia','?')] += 1
    for prov in sorted(byP): p(f"  {prov}: {byP[prov]}")

except Exception as e:
    import traceback
    p(f"ERROR: {e}")
    p(traceback.format_exc())

with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
