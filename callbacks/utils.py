"""Funciones auxiliares compartidas entre callbacks."""

import pandas as pd
from config import CATEGORIAS_DELITOS
# Dedup padre/hijo: fuente unica de verdad compartida con el dashboard
# departamental. Se re-exportan para no romper los call sites existentes
# (`from callbacks.utils import filtrar_df, excluir_hijos_redundantes, ...`).
from dedup_delitos import (  # noqa: F401
    excluir_hijos_redundantes,
    excluir_subcodigos,
    excluir_padres_split,
    filtrar_df,
)


def filtrar_anios(df, anio_inicio, anio_fin):
    """Filtra por rango de años (sin defaults)."""
    if anio_inicio:
        df = df[df["anio"] >= anio_inicio]
    if anio_fin:
        df = df[df["anio"] <= anio_fin]
    return df


def filtrar_periodo(df, anio_inicio, anio_fin):
    """Filtra por rango de años con defaults (si no hay inicio, usa el fin)."""
    anio_fin = anio_fin if anio_fin else df["anio"].max()
    anio_inicio = anio_inicio if anio_inicio else anio_fin
    return df[(df["anio"] >= anio_inicio) & (df["anio"] <= anio_fin)]


def agregar_por_provincia(df_periodo, col, valor):
    """Agrega datos por provincia. Para tasas promedia por año, para cantidades suma."""
    if len(df_periodo) == 0:
        return pd.DataFrame(columns=["provincia", col])

    if valor == "tasa":
        # Primero sumar por provincia+año, luego promediar entre años
        por_anio = df_periodo.groupby(["provincia", "anio"])[col].sum().reset_index()
        return por_anio.groupby("provincia")[col].mean().reset_index()
    else:
        # Sumar todo el período
        return df_periodo.groupby("provincia")[col].sum().reset_index()


def label_valor(metrica, valor, es_rango=False):
    """Genera etiqueta para el eje de valores."""
    if valor == "tasa":
        if es_rango:
            return f"Tasa promedio de {metrica} (c/100k hab.)"
        return f"Tasa de {metrica} (c/100k hab.)"
    return f"Cantidad de {metrica}"


def obtener_serie_nacional(df_nacional, df_fallback, metrica, valor,
                           categoria, delito, anio_inicio, anio_fin):
    """Obtiene una serie temporal nacional (anio + columna de valor) desde el Excel real.

    Retorna DataFrame con columnas: anio, <col> (tasa_hechos/tasa_victimas/hechos/victimas).
    """
    col = f"tasa_{metrica}" if valor == "tasa" else metrica

    if df_nacional is None or len(df_nacional) == 0:
        return pd.DataFrame(columns=["anio", col])

    # Filtrar rango de años
    df_nac = df_nacional[
        (df_nacional["anio"] >= (anio_inicio if anio_inicio else 0)) &
        (df_nacional["anio"] <= (anio_fin if anio_fin else 9999))
    ]

    # Acotar primero (delito o categoría) y deduplicar padre/hijo después.
    # Sin categoría ni delito, suma los padres consolidados = total país.
    if delito and delito != "Todos":
        delito_limpio = delito.replace(" (sin víctimas)", "")
        df_sel = excluir_hijos_redundantes(df_nac[df_nac["delito"] == delito_limpio])
    else:
        df_sel = df_nac
        if categoria and categoria != "Todas":
            delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
            df_sel = excluir_padres_split(df_sel[df_sel["delito"].isin(delitos_cat)])
        df_sel = excluir_hijos_redundantes(df_sel)

    if len(df_sel) == 0 or col not in df_sel.columns:
        return pd.DataFrame(columns=["anio", col])

    # Sumar por año (si hay varios delitos en la categoría)
    result = df_sel.groupby("anio")[col].sum().reset_index()
    result = result.dropna(subset=[col])
    return result


def obtener_delitos_nacional(df_nacional, col, valor, anio_inicio, anio_fin,
                             categoria=None, delito=None):
    """Obtiene datos nacionales por delito para el gráfico de detalle por delito.

    Respeta el filtro de categoría/delito (vía filtrar_df, misma lógica de
    deduplicación padre/hijo que el resto del dashboard).

    Retorna DataFrame con columnas: delito, <col>.
    """
    df_nac = df_nacional[
        (df_nacional["anio"] >= (anio_inicio if anio_inicio else 0)) &
        (df_nacional["anio"] <= (anio_fin if anio_fin else 9999))
    ]
    # Filtrar por categoría/delito y deduplicar padre/hijo
    df_nac = filtrar_df(df_nac, categoria, delito)

    if len(df_nac) == 0 or col not in df_nac.columns:
        return pd.DataFrame(columns=["delito", col])

    if valor == "tasa":
        # Promediar entre años
        por_anio = df_nac.groupby(["delito", "anio"])[col].sum().reset_index()
        return por_anio.groupby("delito")[col].mean().reset_index()
    else:
        # Sumar cantidades
        return df_nac.groupby("delito")[col].sum().reset_index()
