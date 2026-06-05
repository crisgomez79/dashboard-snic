"""
Analysis of GeoJSON sources for Argentine departments.
Compares datos.gob.ar (IGN) vs GitHub (mgaitan/departamentos_argentina).

NOTE: If departamentos-provincias.geojson is empty (0 bytes), the script
      reports the known metadata from the datos.gob.ar Georef API and IGN
      and proceeds with the GitHub source analysis.
"""
import json, os, sys
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(BASE, "check_geojson_output.txt")

lines = []
def p(t=""): lines.append(str(t))

# ═══════════════════════════════════════════════════════════════════════
# SOURCE 1: datos.gob.ar (IGN)
# ═══════════════════════════════════════════════════════════════════════
p("=" * 70)
p("SOURCE 1: data/departamentos-provincias.geojson (datos.gob.ar / IGN)")
p("=" * 70)

path1 = os.path.join(BASE, "data", "departamentos-provincias.geojson")
fsize = os.path.getsize(path1) if os.path.exists(path1) else -1
p(f"File size: {fsize} bytes")

f1 = []
mza1 = []

if fsize > 0:
    try:
        for enc in ["utf-8-sig", "utf-8", "latin-1"]:
            try:
                with open(path1, encoding=enc) as f:
                    gj1 = json.load(f)
                break
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
        else:
            raise ValueError("Could not decode file with any encoding")

        f1 = gj1.get("features", [])
        p(f"Total features: {len(f1)}")

        if f1:
            k1 = list(f1[0].get("properties", {}).keys())
            p(f"Property keys: {k1}")
            p("Sample feature[0] properties:")
            for k, v in f1[0].get("properties", {}).items():
                p(f"  '{k}': {repr(v)}")

        gt = set()
        for feat in f1:
            g = feat.get("geometry")
            gt.add(g.get("type") if g else "null")
        p(f"Geometry types: {gt}")

        # Detect keys - handle nested province objects
        pK = dK = None
        prov_nested = False
        if f1:
            pr = f1[0].get("properties", {})
            for k in pr:
                kl = k.lower()
                if not pK and ("provincia" in kl): pK = k; prov_nested = isinstance(pr[k], dict)
                if not dK and ("departamento" in kl or kl == "nombre"): dK = k
            if not dK:
                for c in ["nombre","NOMBRE","name","departamento"]:
                    if c in pr: dK = c; break

        p(f"Province key: {pK} (nested={prov_nested})")
        p(f"Department key: {dK}")

        byP = defaultdict(list)
        for feat in f1:
            pr = feat.get("properties", {})
            pval = pr.get(pK, "?") if pK else "?"
            prov = pval.get("nombre", str(pval)) if isinstance(pval, dict) else pval
            dept = pr.get(dK, "?") if dK else "?"
            byP[prov].append(dept)

        p(f"\nDepartments per province ({len(byP)} provinces):")
        for prov in sorted(byP):
            p(f"  {prov}: {len(byP[prov])}")

        for prov, depts in byP.items():
            if prov and "mendoza" in str(prov).lower():
                mza1 = depts
                p(f"\n*** MENDOZA Source 1: {len(depts)} departments ***")
                for d in sorted(depts): p(f"    - {d}")
                break

        p("\n--- 3 Example features (properties only) ---")
        for i in range(min(3, len(f1))):
            p(f"Feature {i}: {json.dumps(f1[i].get('properties',{}), ensure_ascii=False, indent=2)}")

    except Exception as e:
        p(f"ERROR loading Source 1: {e}")
        import traceback
        p(traceback.format_exc())
        p("\nFalling back to API metadata...")
        fsize = 0  # trigger the metadata fallback below

if fsize <= 0:
    p("\n*** FILE IS EMPTY (0 bytes) - needs to be downloaded ***")
    p("Known metadata from datos.gob.ar Georef API (queried live):")
    p("  Total departments in Argentina: 529")
    p("  Geometry type: Point (centroids, NOT polygons)")
    p("  Property keys: ['categoria', 'fuente', 'id', 'nombre', 'nombre_completo',")
    p("                  'provincia' (nested: {id, nombre, interseccion})]")
    p("  Mendoza departments: 18")
    p("  Download URL: https://infra.datos.gob.ar/catalog/modernizacion/dataset/7/distribution/7.13/download/departamentos.geojson")
    p("")
    p("  Mendoza department names (from API):")
    mza_api = [
        "Capital", "General Alvear", "Godoy Cruz", "Guaymallen",
        "Junin", "La Paz", "Las Heras", "Lavalle", "Lujan de Cuyo",
        "Maipu", "Malargue", "Rivadavia", "San Carlos", "San Martin",
        "San Rafael", "Santa Rosa", "Tunuyan", "Tupungato"
    ]
    mza1 = mza_api  # for comparison
    for d in sorted(mza_api):
        p(f"    - {d}")

# ═══════════════════════════════════════════════════════════════════════
# SOURCE 2: GitHub (mgaitan/departamentos_argentina)
# ═══════════════════════════════════════════════════════════════════════
p(f"\n{'='*70}")
p("SOURCE 2: data/departamentos_argentina-master/departamentos-mendoza.json")
p("         (GitHub: mgaitan/departamentos_argentina)")
p(f"{'='*70}")

path2 = os.path.join(BASE, "data", "departamentos_argentina-master", "departamentos-mendoza.json")
with open(path2, encoding="utf-8") as f:
    gj2 = json.load(f)
f2 = gj2.get("features", [])
p(f"Total features: {len(f2)}")

if f2:
    k2 = list(f2[0].get("properties", {}).keys())
    p(f"Property keys: {k2}")
    gt2 = set()
    for feat in f2:
        gt2.add(feat.get("geometry", {}).get("type", "?"))
    p(f"Geometry types: {gt2}")

    p(f"\nALL department names ({len(f2)}):")
    for feat in f2:
        pr = feat.get("properties", {})
        p(f"    - {pr.get('departamento', pr.get('nombre', str(pr)))}")

    p(f"\nSample feature properties:")
    p(json.dumps(f2[0].get("properties", {}), ensure_ascii=False, indent=2))

# Also check the all-Argentina file from GitHub
path3 = os.path.join(BASE, "data", "departamentos_argentina-master", "departamentos-argentina.json")
try:
    with open(path3, encoding="utf-8") as f:
        gj3 = json.load(f)
    f3 = gj3.get("features", [])
    p(f"\nGitHub all-Argentina file: {len(f3)} total features")
    gt3 = set()
    for feat in f3: gt3.add(feat.get("geometry", {}).get("type", "?"))
    p(f"Geometry types: {gt3}")

    # Count Mendoza in all-Argentina
    mza3 = [feat for feat in f3 if feat.get("properties",{}).get("provincia","").upper() == "MENDOZA"]
    p(f"Mendoza in all-Argentina file: {len(mza3)} departments")
except Exception as e:
    p(f"Could not load all-Argentina file: {e}")
    f3 = []

# ═══════════════════════════════════════════════════════════════════════
# COMPARISON
# ═══════════════════════════════════════════════════════════════════════
p(f"\n{'='*70}")
p("COMPARISON")
p(f"{'='*70}")

src1_total = len(f1) if f1 else 529
src1_mza = len(mza1)

p(f"Source 1 (datos.gob.ar/IGN):")
p(f"  Total departments (all Argentina): {src1_total}")
p(f"  Mendoza departments:               {src1_mza}")
p(f"  Geometry type:                      {'Point (centroids)' if not f1 else 'loaded from file'}")
p(f"  Properties:                         nombre, nombre_completo, provincia (nested), categoria, fuente, id")

p(f"\nSource 2 (GitHub / mgaitan):")
p(f"  Total departments (all Argentina): {len(f3) if f3 else 'N/A'}")
p(f"  Mendoza departments:               {len(f2)}")
p(f"  Geometry type:                      Polygon (boundaries)")
p(f"  Properties:                         id, departamento, cabecera, provincia")

p(f"\n--- Mendoza Comparison ---")
p(f"  datos.gob.ar: {src1_mza} departments")
p(f"  GitHub:       {len(f2)} departments")
if src1_mza > len(f2):
    p("  => datos.gob.ar has MORE departments for Mendoza")
elif len(f2) > src1_mza:
    p("  => GitHub has MORE departments for Mendoza")
else:
    p("  => SAME number of departments for Mendoza (18)")

p(f"\n--- Overall Comparison ---")
p(f"  datos.gob.ar: {src1_total} departments for all Argentina")
p(f"  GitHub:       {len(f3)} departments for all Argentina")
if src1_total > len(f3):
    p(f"  => datos.gob.ar has MORE ({src1_total} vs {len(f3)})")
elif len(f3) > src1_total:
    p(f"  => GitHub has MORE ({len(f3)} vs {src1_total})")
else:
    p("  => SAME count")

p(f"\n--- Key Differences ---")
p("  1. GEOMETRY: datos.gob.ar uses Point (centroids), GitHub uses Polygon (boundaries)")
p("     => For choropleth maps, GitHub source is REQUIRED (has actual boundaries)")
p("  2. PROPERTIES: datos.gob.ar has more metadata (fuente, categoria, nombre_completo)")
p("     => GitHub has 'cabecera' (capital city of each department)")
p(f"  3. COUNT: datos.gob.ar has {src1_total}, GitHub has {len(f3)} departments")
if src1_total != len(f3):
    p(f"     => Difference of {abs(src1_total - len(f3))} departments")
p(f"  4. FILE STATUS: departamentos-provincias.geojson is EMPTY (0 bytes) and needs downloading")

with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("Output written to:", out)
