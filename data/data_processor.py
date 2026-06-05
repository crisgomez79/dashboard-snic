"""Procesador de datos SNIC para el dashboard provincial."""

import os
import pandas as pd
import numpy as np

from config import (
    PROVINCIAS, TODOS_LOS_DELITOS, DELITOS_CON_VICTIMAS,
    FACTOR_TASA, EXCEL_PATH, EXCEL_NACIONAL_PATH,
    CATEGORIAS_DELITOS, DELITO_A_CATEGORIA,
)


def load_dataframe(excel_path=None):
    """Carga el DataFrame principal desde el Excel SNIC provincial.

    Si el archivo Excel no existe, genera datos de demostración.

    Returns:
        pd.DataFrame con columnas:
            - provincia: nombre de la provincia
            - anio: año (int)
            - delito: nombre del delito
            - categoria: categoría del delito
            - hechos: cantidad de hechos delictivos (int)
            - victimas: cantidad de víctimas (int o NaN si no aplica)
            - poblacion: población estimada de la provincia
            - tasa_hechos: hechos cada 100.000 hab
            - tasa_victimas: víctimas cada 100.000 hab (o NaN)
            - tiene_victimas: bool
            - victimas_masc: víctimas masculinas (int o NaN)
            - victimas_fem: víctimas femeninas (int o NaN)
            - victimas_sd: víctimas sin dato de género (int o NaN)
    """
    if excel_path is None:
        excel_path = EXCEL_PATH

    if os.path.exists(excel_path):
        df = _cargar_excel(excel_path)
    else:
        print(f"[INFO] Excel no encontrado en {excel_path}. Generando datos de demostración.")
        df = _generar_datos_demo()

    return df


def _cargar_excel(excel_path):
    """Carga y procesa el Excel de datos SNIC provinciales."""
    df_raw = pd.read_excel(excel_path, engine="openpyxl")

    # Normalizar nombres de columnas
    df_raw.columns = df_raw.columns.str.strip().str.lower()

    # Eliminar columnas duplicadas (ej: "provincia" aparece dos veces)
    df_raw = df_raw.loc[:, ~df_raw.columns.duplicated()]

    # Mapeo flexible de columnas esperadas
    col_map = {}
    for col in df_raw.columns:
        col_lower = col.lower()
        if col_lower in ("provincia", "provincia_nombre"):
            col_map[col] = "provincia"
        elif col_lower in ("año", "anio", "year"):
            col_map[col] = "anio"
        elif col_lower in ("codigo_delito_snic_nombre",) or ("delito" in col_lower and "nombre" in col_lower):
            col_map[col] = "delito"
        elif "delito" in col_lower and "tipo" in col_lower:
            col_map[col] = "delito"
        elif col_lower in ("hechos", "cantidad_hechos", "cant_hechos"):
            col_map[col] = "hechos"
        elif col_lower in ("victimas", "cantidad_victimas", "cant_victimas", "víctimas"):
            col_map[col] = "victimas"
        elif col_lower in ("cantidad_victimas_masc", "victimas_masc", "cant_victimas_masc"):
            col_map[col] = "victimas_masc"
        elif col_lower in ("cantidad_victimas_fem", "victimas_fem", "cant_victimas_fem"):
            col_map[col] = "victimas_fem"
        elif col_lower in ("cantidad_victimas_sd", "victimas_sd", "cant_victimas_sd"):
            col_map[col] = "victimas_sd"
        elif col_lower in ("codigo_delito_snic_id", "cod_delito", "codigo_delito"):
            col_map[col] = "cod_delito"

    if col_map:
        df_raw = df_raw.rename(columns=col_map)

    # Asegurar columnas mínimas
    required = ["provincia", "anio", "delito", "hechos"]
    for col in required:
        if col not in df_raw.columns:
            raise ValueError(f"Columna requerida '{col}' no encontrada en el Excel. "
                             f"Columnas disponibles: {list(df_raw.columns)}")

    df = df_raw.copy()
    df["provincia"] = df["provincia"].str.strip()
    df["delito"] = df["delito"].str.strip()

    # Asegurar que cod_delito sea string (para manejar códigos como "11_1")
    if "cod_delito" in df.columns:
        df["cod_delito"] = df["cod_delito"].astype(str).str.strip()

    # Normalizar nombres de provincias para que coincidan con config.PROVINCIAS
    NORM_PROVINCIAS = {
        "Ciudad Autónoma de Buenos Aires": "CABA",
        "Tierra del Fuego, Antártida e Islas del Atlántico Sur": "Tierra del Fuego",
    }
    df["provincia"] = df["provincia"].replace(NORM_PROVINCIAS)
    df["anio"] = df["anio"].astype(int)
    df["hechos"] = pd.to_numeric(df["hechos"], errors="coerce").fillna(0).astype(int)

    if "victimas" not in df.columns:
        df["victimas"] = np.nan

    # Agregar categoría
    df["categoria"] = df["delito"].map(DELITO_A_CATEGORIA).fillna("Otros")

    # Agregar poblacion
    df["poblacion"] = df["provincia"].map(PROVINCIAS)

    # Usar tasas del Excel tal cual vienen del Ministerio de la Nación.
    # Si el Excel no trae la columna de tasa, queda NaN (no se fabrica).
    if "tasa_hechos" not in df.columns:
        df["tasa_hechos"] = np.nan
    else:
        df["tasa_hechos"] = pd.to_numeric(df["tasa_hechos"], errors="coerce")

    if "tasa_victimas" not in df.columns:
        df["tasa_victimas"] = np.nan
    else:
        df["tasa_victimas"] = pd.to_numeric(df["tasa_victimas"], errors="coerce")

    # Flag de víctimas
    df["tiene_victimas"] = df["delito"].isin(DELITOS_CON_VICTIMAS)

    # Columnas de género si no existen
    for col in ["victimas_masc", "victimas_fem", "victimas_sd"]:
        if col not in df.columns:
            df[col] = np.where(df["tiene_victimas"], 0, np.nan)

    return df


def _generar_datos_demo():
    """Genera un DataFrame de demostración con datos sintéticos realistas."""
    np.random.seed(42)
    provincias = list(PROVINCIAS.keys())
    anios = list(range(2015, 2025))

    # Seleccionar un subconjunto representativo de delitos
    delitos_demo = [
        "Homicidios dolosos",
        "Homicidios dolosos en grado de tentativa",
        "Muertes en accidentes viales",
        "Lesiones dolosas",
        "Lesiones culposas en accidentes de tránsito",
        "Amenazas",
        "Abuso sexual con acceso carnal (violaciones)",
        "Abuso sexual simple",
        "Abuso sexual agravado",
        "Robos (excluye agravados por lesiones y/o muertes)",
        "Tentativas de robo (excluye agravadas por lesiones y/o muertes)",
        "Hurtos",
        "Tentativas de hurto",
        "Estafas y defraudaciones (salvo virtuales) y usura",
        "Estafas y defraudaciones asistidas virtualmente",
        "Acceso ilegal a sist. informáticos y daños informáticos",
        "Comercialización y entrega de estupefacientes",
        "Tenencia simple de estupefacientes",
        "Delitos contra la administración pública",
        "Suicidios (consumados)",
    ]

    # Tasas base por cada 100k hab (orden de delitos_demo)
    tasas_base = {
        "Homicidios dolosos": 5.0,
        "Homicidios dolosos en grado de tentativa": 3.5,
        "Muertes en accidentes viales": 8.0,
        "Lesiones dolosas": 350.0,
        "Lesiones culposas en accidentes de tránsito": 120.0,
        "Amenazas": 400.0,
        "Abuso sexual con acceso carnal (violaciones)": 8.0,
        "Abuso sexual simple": 20.0,
        "Abuso sexual agravado": 4.0,
        "Robos (excluye agravados por lesiones y/o muertes)": 500.0,
        "Tentativas de robo (excluye agravadas por lesiones y/o muertes)": 100.0,
        "Hurtos": 600.0,
        "Tentativas de hurto": 80.0,
        "Estafas y defraudaciones (salvo virtuales) y usura": 150.0,
        "Estafas y defraudaciones asistidas virtualmente": 50.0,
        "Acceso ilegal a sist. informáticos y daños informáticos": 10.0,
        "Comercialización y entrega de estupefacientes": 30.0,
        "Tenencia simple de estupefacientes": 40.0,
        "Delitos contra la administración pública": 25.0,
        "Suicidios (consumados)": 7.0,
    }

    rows = []
    for prov in provincias:
        pob = PROVINCIAS[prov]
        # Factor provincial aleatorio para dar variabilidad
        factor_prov = np.random.uniform(0.5, 1.8)

        for anio in anios:
            # Tendencia temporal ligera
            factor_anio = 1.0 + (anio - 2015) * np.random.uniform(-0.02, 0.02)

            for delito in delitos_demo:
                tasa = tasas_base[delito]
                tasa_ajustada = tasa * factor_prov * factor_anio
                # Ruido aleatorio
                tasa_final = max(0, tasa_ajustada * np.random.uniform(0.7, 1.3))
                hechos = max(0, int(round(tasa_final * pob / FACTOR_TASA)))

                con_victimas = delito in DELITOS_CON_VICTIMAS
                if con_victimas:
                    # Víctimas ~ hechos * factor
                    victimas = max(0, int(round(hechos * np.random.uniform(0.9, 1.3))))
                    masc = int(round(victimas * np.random.uniform(0.55, 0.75)))
                    fem = int(round(victimas * np.random.uniform(0.2, 0.4)))
                    sd = max(0, victimas - masc - fem)
                else:
                    victimas = np.nan
                    masc = np.nan
                    fem = np.nan
                    sd = np.nan

                rows.append({
                    "provincia": prov,
                    "anio": anio,
                    "delito": delito,
                    "hechos": hechos,
                    "victimas": victimas,
                    "victimas_masc": masc,
                    "victimas_fem": fem,
                    "victimas_sd": sd,
                })

    df = pd.DataFrame(rows)

    # Agregar columnas calculadas
    df["categoria"] = df["delito"].map(DELITO_A_CATEGORIA).fillna("Otros")
    df["poblacion"] = df["provincia"].map(PROVINCIAS)
    df["tasa_hechos"] = df["hechos"] / df["poblacion"] * FACTOR_TASA
    df["tasa_victimas"] = np.where(
        df["victimas"].notna(),
        df["victimas"] / df["poblacion"] * FACTOR_TASA,
        np.nan
    )
    df["tiene_victimas"] = df["delito"].isin(DELITOS_CON_VICTIMAS)

    return df


def get_codigos_delitos(df):
    """Retorna diccionario {nombre_delito: codigo} desde el DataFrame."""
    if "cod_delito" not in df.columns:
        return {}
    mapping = df.drop_duplicates(subset=["delito"])[["delito", "cod_delito"]]
    return dict(zip(mapping["delito"], mapping["cod_delito"].astype(str)))


def get_anios_disponibles(df):
    """Retorna lista ordenada de años disponibles."""
    return sorted(df["anio"].unique().tolist())


def get_delitos_disponibles(df, categoria=None):
    """Retorna lista de delitos disponibles, opcionalmente filtrada por categoría."""
    if categoria and categoria != "Todas":
        delitos = CATEGORIAS_DELITOS.get(categoria, [])
        return [d for d in delitos if d in df["delito"].unique()]
    return sorted(df["delito"].unique().tolist())


def get_ultima_actualizacion(excel_path=None):
    """Retorna la fecha de última modificación del archivo de datos."""
    if excel_path is None:
        excel_path = EXCEL_PATH
    if os.path.exists(excel_path):
        import datetime
        ts = os.path.getmtime(excel_path)
        return datetime.datetime.fromtimestamp(ts).strftime("%d/%m/%Y")
    return "Datos de demostración"


def load_datos_nacionales(excel_path=None):
    """Carga los datos nacionales desde snic-pais.xlsx.

    El archivo tiene una sola hoja en formato largo (una fila por delito-año),
    con la misma nomenclatura de delitos que el archivo provincial.

    Retorna un DataFrame con columnas:
        - delito: nombre del delito
        - anio: año (int)
        - hechos: cantidad nacional de hechos (o NaN si no hay dato)
        - victimas: cantidad nacional de víctimas (o NaN)
        - tasa_hechos: tasa nacional de hechos c/100k (o NaN)
        - tasa_victimas: tasa nacional de víctimas c/100k (o NaN)
        - cod_delito: código SNIC (str); permite excluir sub-códigos al agregar
        - categoria: categoría del delito

    El archivo NO trae una tasa general del país: el total se obtiene aguas
    abajo sumando los delitos padre (sub-códigos excluidos), que reconstruye
    la tasa general oficial sin fabricar datos.
    """
    if excel_path is None:
        excel_path = EXCEL_NACIONAL_PATH

    cols_vacias = ["delito", "anio", "hechos", "victimas",
                   "tasa_hechos", "tasa_victimas", "cod_delito", "categoria"]
    if not os.path.exists(excel_path):
        print(f"[INFO] Excel nacional no encontrado en {excel_path}.")
        return pd.DataFrame(columns=cols_vacias)

    # Hoja única en formato largo
    df_raw = pd.read_excel(excel_path, sheet_name=0, engine="openpyxl")
    df_raw.columns = df_raw.columns.str.strip().str.lower()

    # Mapeo de columnas del Excel a los nombres internos
    col_map = {
        "anio": "anio",
        "año": "anio",
        "codigo_delito_snic_id": "cod_delito",
        "codigo_delito_snic_nombre": "delito",
        "cantidad_hechos": "hechos",
        "cantidad_victimas": "victimas",
        "tasa_hechos": "tasa_hechos",
        "tasa_victimas": "tasa_victimas",
    }
    df = df_raw.rename(columns={c: col_map[c] for c in df_raw.columns if c in col_map})

    # Columnas mínimas requeridas
    for col in ("delito", "anio"):
        if col not in df.columns:
            raise ValueError(f"Columna requerida '{col}' no encontrada en el Excel nacional. "
                             f"Columnas disponibles: {list(df_raw.columns)}")

    df["delito"] = df["delito"].astype(str).str.strip()
    df["anio"] = df["anio"].astype(int)
    df["cod_delito"] = df["cod_delito"].astype(str).str.strip() if "cod_delito" in df.columns else ""

    # Cantidades y tasas: tal cual vienen del Excel; si falta la columna, NaN.
    for col in ("hechos", "victimas", "tasa_hechos", "tasa_victimas"):
        df[col] = pd.to_numeric(df[col], errors="coerce") if col in df.columns else np.nan

    # Categoría (misma lógica que el resto del dashboard)
    df["categoria"] = df["delito"].map(DELITO_A_CATEGORIA).fillna("Otros")

    df_nacional = df[["delito", "anio", "hechos", "victimas",
                      "tasa_hechos", "tasa_victimas", "cod_delito", "categoria"]].copy()

    print(f"  Datos nacionales cargados: {len(df_nacional)} registros, "
          f"{df_nacional['delito'].nunique()} delitos, "
          f"{df_nacional['anio'].nunique()} años")

    return df_nacional


def filtrar_datos(df, provincia=None, anio_inicio=None, anio_fin=None,
                  categoria=None, delito=None):
    """Filtra el DataFrame según los criterios indicados."""
    mask = pd.Series(True, index=df.index)

    if provincia and provincia != "Todas":
        mask &= df["provincia"] == provincia

    if anio_inicio is not None:
        mask &= df["anio"] >= anio_inicio

    if anio_fin is not None:
        mask &= df["anio"] <= anio_fin

    if categoria and categoria != "Todas":
        delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
        mask &= df["delito"].isin(delitos_cat)

    if delito and delito != "Todos":
        # Limpiar posible sufijo "(sin víctimas)"
        delito_limpio = delito.replace(" (sin víctimas)", "")
        mask &= df["delito"] == delito_limpio

    return df[mask].copy()
