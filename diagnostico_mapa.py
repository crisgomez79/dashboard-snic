"""Diagnostico: comparar nombres de departamentos entre GeoJSON y Excel."""
import json
import unicodedata

def quitar_acentos(texto):
    if not isinstance(texto, str):
        return texto
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c))

# 1. Nombres del GeoJSON
ruta_geojson = "data/departamentos_argentina-master/departamentos-mendoza.json"
with open(ruta_geojson, "r", encoding="utf-8") as f:
    geojson = json.load(f)

nombres_geojson = []
for feat in geojson["features"]:
    raw = feat["properties"]["departamento"]
    norm = quitar_acentos(raw.upper().strip())
    nombres_geojson.append((raw, norm))

print("=== GeoJSON: departamento (raw -> normalizado) ===")
for raw, norm in sorted(nombres_geojson, key=lambda x: x[1]):
    print(f"  '{raw}' -> '{norm}'")

# 2. Nombres del Excel
import pandas as pd
df = pd.read_excel("data/snic_departamentos_2000_2024.xlsx", engine="openpyxl")
df.columns = df.columns.str.strip().str.lower()
mendoza = df[df["provincia_nombre"].str.contains("Mendoza", case=False, na=False)]
deptos_excel = mendoza["departamento_nombre"].unique()

nombres_excel = []
for d in deptos_excel:
    norm = quitar_acentos(str(d).strip().upper())
    nombres_excel.append((d, norm))

print("\n=== Excel: departamento_nombre (raw -> normalizado) ===")
for raw, norm in sorted(nombres_excel, key=lambda x: x[1]):
    print(f"  '{raw}' -> '{norm}'")

# 3. Comparar
set_geojson = set(n for _, n in nombres_geojson)
set_excel = set(n for _, n in nombres_excel)

print(f"\n=== En GeoJSON pero NO en Excel ({len(set_geojson - set_excel)}) ===")
for n in sorted(set_geojson - set_excel):
    print(f"  {n}")

print(f"\n=== En Excel pero NO en GeoJSON ({len(set_excel - set_geojson)}) ===")
for n in sorted(set_excel - set_geojson):
    print(f"  {n}")

print(f"\n=== Coinciden ({len(set_geojson & set_excel)}) ===")
for n in sorted(set_geojson & set_excel):
    print(f"  {n}")
