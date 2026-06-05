import pandas as pd
import sys

print(f"Python: {sys.version}")
print(f"Pandas: {pd.__version__}")

file_path = r"C:\Users\mgomez\Documents\dashboard_snic\data\snic_departamentos_2000_2024.xlsx"

# Read Excel file to get sheet names
xls = pd.ExcelFile(file_path)
print(f"\n=== SHEET NAMES ===")
print(xls.sheet_names)

# Read first sheet
df = pd.read_excel(xls, sheet_name=0)

print(f"\n=== SHAPE ===")
print(f"{df.shape[0]} rows x {df.shape[1]} columns")

print(f"\n=== COLUMNS ===")
for i, col in enumerate(df.columns):
    print(f"  {i}: {col} (dtype: {df[col].dtype})")

print(f"\n=== FIRST 5 ROWS ===")
print(df.head().to_string())

print(f"\n=== KEY COLUMN ANALYSIS ===")
# Check for key columns (case-insensitive search)
cols_lower = {c.lower(): c for c in df.columns}

key_names = ['provincia', 'departamento', 'year', 'anio', 'año', 'delito', 'tipo_delito', 'cantidad', 'hechos', 'poblacion', 'population', 'tasa']
for key in key_names:
    for cl, orig in cols_lower.items():
        if key in cl:
            nunique = df[orig].nunique()
            print(f"\n  '{orig}': {nunique} unique values")
            if nunique <= 30:
                print(f"    Values: {sorted(df[orig].dropna().unique().tolist())}")
            else:
                examples = df[orig].dropna().unique()[:10].tolist()
                print(f"    Examples (first 10): {examples}")

# Check for population-like columns
print(f"\n=== POPULATION COLUMNS CHECK ===")
pop_cols = [c for c in df.columns if any(x in c.lower() for x in ['pobl', 'pop', 'hab', 'censo'])]
if pop_cols:
    print(f"Found: {pop_cols}")
    for c in pop_cols:
        print(f"  {c}: min={df[c].min()}, max={df[c].max()}, nulls={df[c].isna().sum()}")
else:
    print("No population columns found.")

# Check for rate columns
rate_cols = [c for c in df.columns if any(x in c.lower() for x in ['tasa', 'rate'])]
if rate_cols:
    print(f"\nRate columns: {rate_cols}")

print(f"\n=== NULL COUNTS ===")
nulls = df.isnull().sum()
print(nulls[nulls > 0].to_string() if nulls.any() else "No nulls found.")

# If multiple sheets, show info about others
if len(xls.sheet_names) > 1:
    for sheet in xls.sheet_names[1:]:
        df2 = pd.read_excel(xls, sheet_name=sheet)
        print(f"\n=== SHEET: {sheet} ===")
        print(f"Shape: {df2.shape}")
        print(f"Columns: {list(df2.columns)}")
