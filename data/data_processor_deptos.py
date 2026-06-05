"""Procesador de datos SNIC departamentales para el dashboard."""

import os
import pandas as pd
import numpy as np

from config import (
    DELITOS_CON_VICTIMAS, DELITO_A_CATEGORIA, EXCEL_NACIONAL_PATH,
)
from config_deptos import EXCEL_DEPTOS_PATH


# Códigos INDEC de provincia -> nombre (cuando el Excel trae provincia_id en vez
# del nombre). Coinciden con las claves de config.PROVINCIAS.
PROVINCIA_ID_A_NOMBRE = {
    2: "CABA", 6: "Buenos Aires", 10: "Catamarca", 14: "Córdoba",
    18: "Corrientes", 22: "Chaco", 26: "Chubut", 30: "Entre Ríos",
    34: "Formosa", 38: "Jujuy", 42: "La Pampa", 46: "La Rioja",
    50: "Mendoza", 54: "Misiones", 58: "Neuquén", 62: "Río Negro",
    66: "Salta", 70: "San Juan", 74: "San Luis", 78: "Santa Cruz",
    82: "Santa Fe", 86: "Santiago del Estero", 90: "Tucumán",
    94: "Tierra del Fuego",
}


def _mapa_codigo_a_delito():
    """Construye {codigo_snic: nombre_delito} desde el archivo nacional.

    El Excel departamental nuevo trae sólo el código del delito (sin nombre);
    la codificación SNIC es la misma que en el archivo nacional, así que de ahí
    se obtienen los nombres (que ya coinciden con config.CATEGORIAS_DELITOS).
    """
    if not os.path.exists(EXCEL_NACIONAL_PATH):
        return {}
    dfn = pd.read_excel(EXCEL_NACIONAL_PATH, sheet_name=0, engine="openpyxl")
    dfn.columns = dfn.columns.str.strip().str.lower()
    cod_col, nom_col = "codigo_delito_snic_id", "codigo_delito_snic_nombre"
    if cod_col not in dfn.columns or nom_col not in dfn.columns:
        return {}
    m = dfn.drop_duplicates(subset=[cod_col])[[cod_col, nom_col]]
    return dict(zip(m[cod_col].astype(str).str.strip(),
                    m[nom_col].astype(str).str.strip()))


def load_dataframe_deptos(excel_path=None):
    """Carga el DataFrame departamental desde el Excel SNIC.

    Returns:
        pd.DataFrame con columnas:
            - provincia: nombre de la provincia
            - departamento: nombre del departamento
            - departamento_id: ID del departamento
            - anio: ano (int)
            - delito: nombre del delito
            - cod_delito: codigo SNIC del delito (string)
            - categoria: categoria del delito
            - hechos: cantidad de hechos delictivos (int)
            - victimas: cantidad de victimas (int o NaN)
            - tasa_hechos: tasa de hechos c/100k hab
            - tasa_victimas: tasa de victimas c/100k hab (o NaN)
            - tiene_victimas: bool
            - victimas_masc: victimas masculinas (int o NaN)
            - victimas_fem: victimas femeninas (int o NaN)
            - victimas_sd: victimas sin dato de genero (int o NaN)
    """
    if excel_path is None:
        excel_path = EXCEL_DEPTOS_PATH

    if not os.path.exists(excel_path):
        print(f"[ERROR] Excel departamental no encontrado en {excel_path}")
        return pd.DataFrame()

    print(f"Cargando Excel departamental: {excel_path}")
    df_raw = pd.read_excel(excel_path, engine="openpyxl")

    # Normalizar nombres de columnas
    df_raw.columns = df_raw.columns.str.strip().str.lower()
    df_raw = df_raw.loc[:, ~df_raw.columns.duplicated()]

    # Eliminar columna cod_delito original si existe (usaremos codigo_delito_snic_id)
    if "cod_delito" in df_raw.columns and "codigo_delito_snic_id" in df_raw.columns:
        df_raw = df_raw.drop(columns=["cod_delito"])

    # Mapeo de columnas del Excel a nombres internos
    col_map = {}
    for col in df_raw.columns:
        cl = col.lower()
        if cl == "provincia_nombre":
            col_map[col] = "provincia"
        elif cl == "departamento_nombre":
            col_map[col] = "departamento"
        elif cl == "departamento_id":
            col_map[col] = "departamento_id"
        elif cl in ("anio", "ano", "año"):
            col_map[col] = "anio"
        elif cl == "codigo_delito_snic_nombre":
            col_map[col] = "delito"
        elif cl in ("codigo_delito_snic_id", "cod_delito"):
            col_map[col] = "cod_delito"
        elif cl == "cantidad_hechos":
            col_map[col] = "hechos"
        elif cl == "cantidad_victimas":
            col_map[col] = "victimas"
        elif cl == "cantidad_victimas_masc":
            col_map[col] = "victimas_masc"
        elif cl == "cantidad_victimas_fem":
            col_map[col] = "victimas_fem"
        elif cl == "cantidad_victimas_sd":
            col_map[col] = "victimas_sd"
        elif cl == "tasa_hechos":
            col_map[col] = "tasa_hechos"
        elif cl == "tasa_victimas":
            col_map[col] = "tasa_victimas"

    if col_map:
        df_raw = df_raw.rename(columns=col_map)

    # El Excel nuevo trae IDs en vez de nombres: derivar provincia y delito.
    # Nombre de provincia desde provincia_id (códigos INDEC).
    if "provincia" not in df_raw.columns and "provincia_id" in df_raw.columns:
        ids = pd.to_numeric(df_raw["provincia_id"], errors="coerce").astype("Int64")
        df_raw["provincia"] = ids.map(PROVINCIA_ID_A_NOMBRE)
    # Nombre de delito desde el código SNIC (tabla del archivo nacional).
    if "delito" not in df_raw.columns and "cod_delito" in df_raw.columns:
        mapa_delito = _mapa_codigo_a_delito()
        df_raw["delito"] = df_raw["cod_delito"].astype(str).str.strip().map(mapa_delito)

    # Verificar columnas minimas
    required = ["provincia", "departamento", "anio", "delito", "hechos"]
    for col in required:
        if col not in df_raw.columns:
            raise ValueError(f"Columna requerida '{col}' no encontrada. "
                             f"Columnas disponibles: {list(df_raw.columns)}")

    df = df_raw.copy()

    # Limpiar strings
    df["provincia"] = df["provincia"].str.strip()
    df["departamento"] = df["departamento"].str.strip()
    df["delito"] = df["delito"].str.strip()

    # Normalizar nombres de provincias
    NORM_PROVINCIAS = {
        "Ciudad Autónoma de Buenos Aires": "CABA",
        "Tierra del Fuego, Antártida e Islas del Atlántico Sur": "Tierra del Fuego",
    }
    df["provincia"] = df["provincia"].replace(NORM_PROVINCIAS)

    # Asegurar tipos
    df["anio"] = df["anio"].astype(int)
    df["hechos"] = pd.to_numeric(df["hechos"], errors="coerce").fillna(0).astype(int)

    if "cod_delito" in df.columns:
        df["cod_delito"] = df["cod_delito"].astype(str).str.strip()

    if "victimas" not in df.columns:
        df["victimas"] = np.nan

    # Agregar categoria
    df["categoria"] = df["delito"].map(DELITO_A_CATEGORIA).fillna("Otros")

    # Asegurar tasas
    if "tasa_hechos" not in df.columns:
        df["tasa_hechos"] = 0
    else:
        df["tasa_hechos"] = pd.to_numeric(df["tasa_hechos"], errors="coerce").fillna(0)

    if "tasa_victimas" not in df.columns:
        df["tasa_victimas"] = np.nan
    else:
        df["tasa_victimas"] = pd.to_numeric(df["tasa_victimas"], errors="coerce")

    # Flag de victimas
    df["tiene_victimas"] = df["delito"].isin(DELITOS_CON_VICTIMAS)

    # Columnas de genero si no existen
    for col in ["victimas_masc", "victimas_fem", "victimas_sd"]:
        if col not in df.columns:
            df[col] = np.where(df["tiene_victimas"], 0, np.nan)

    # Excluir "Departamento sin determinar" (no tiene ubicacion geografica)
    df = df[~df["departamento"].str.lower().str.contains("sin determinar", na=False)]

    # Normalizar nombres de departamentos para coincidir con GeoJSON
    # El GeoJSON usa mayusculas sin acentos (ej: "GUAYMALLEN")
    # El Excel puede tener acentos (ej: "Guaymallén") y espacios extra
    df["departamento_upper"] = df["departamento"].str.strip().str.upper().apply(_quitar_acentos)

    return df


def _quitar_acentos(texto):
    """Quita acentos/tildes de un texto para normalizar comparaciones."""
    import unicodedata
    if not isinstance(texto, str):
        return texto
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def get_anios_disponibles(df):
    """Retorna lista ordenada de anos disponibles."""
    return sorted(df["anio"].unique().tolist())


def get_codigos_delitos(df):
    """Retorna diccionario {nombre_delito: codigo}."""
    if "cod_delito" not in df.columns:
        return {}
    mapping = df.drop_duplicates(subset=["delito"])[["delito", "cod_delito"]]
    return dict(zip(mapping["delito"], mapping["cod_delito"].astype(str)))


def get_provincias_disponibles(df):
    """Retorna lista ordenada de provincias disponibles."""
    return sorted(df["provincia"].unique().tolist())


def get_departamentos_provincia(df, provincia):
    """Retorna lista ordenada de departamentos de una provincia."""
    deptos = df[df["provincia"] == provincia]["departamento"].unique()
    return sorted(deptos.tolist())


def get_ultima_actualizacion(excel_path=None):
    """Retorna la fecha de ultima modificacion del archivo de datos."""
    if excel_path is None:
        excel_path = EXCEL_DEPTOS_PATH
    if os.path.exists(excel_path):
        import datetime
        ts = os.path.getmtime(excel_path)
        return datetime.datetime.fromtimestamp(ts).strftime("%d/%m/%Y")
    return "Sin datos"
