"""Funciones auxiliares compartidas entre callbacks departamentales."""

import pandas as pd
# Dedup padre/hijo: MISMA fuente unica de verdad que el dashboard provincial.
# Antes este modulo tenia su propia version vieja de excluir_subcodigos/filtrar_df
# que se desincronizo y causaba subconteo (categorias de hijos) y doble conteo
# (tabla). Ahora hereda la logica correcta del modulo compartido.
from dedup_delitos import (  # noqa: F401
    filtrar_df,
    excluir_subcodigos,
    excluir_hijos_redundantes,
    excluir_padres_split,
)


def filtrar_anios(df, anio_inicio, anio_fin):
    """Filtra por rango de anios (sin defaults)."""
    if anio_inicio:
        df = df[df["anio"] >= anio_inicio]
    if anio_fin:
        df = df[df["anio"] <= anio_fin]
    return df


def filtrar_periodo(df, anio_inicio, anio_fin):
    """Filtra por rango de anios con defaults (si no hay inicio, usa el fin)."""
    anio_fin = anio_fin if anio_fin else df["anio"].max()
    anio_inicio = anio_inicio if anio_inicio else anio_fin
    return df[(df["anio"] >= anio_inicio) & (df["anio"] <= anio_fin)]


def agregar_por_departamento(df_periodo, col, valor):
    """Agrega datos por departamento. Para tasas promedia por anio, para cantidades suma.

    Preserva la columna departamento_upper para emparejar con GeoJSON.
    """
    if len(df_periodo) == 0:
        return pd.DataFrame(columns=["departamento", "departamento_upper", col])

    # Agrupar por departamento_upper (normalizado) para que coincida con GeoJSON
    group_cols = ["departamento_upper"]

    if valor == "tasa":
        por_anio = df_periodo.groupby(group_cols + ["anio"])[col].sum().reset_index()
        agg = por_anio.groupby(group_cols)[col].mean().reset_index()
    else:
        agg = df_periodo.groupby(group_cols)[col].sum().reset_index()

    # Recuperar nombre original del departamento (para mostrar en hover/labels)
    depto_map = df_periodo.drop_duplicates("departamento_upper")[["departamento_upper", "departamento"]]
    agg = agg.merge(depto_map, on="departamento_upper", how="left")

    return agg


def normalizar_deptos(departamento):
    """Normaliza el valor del filtro de departamentos.

    Retorna (lista_deptos, es_todos):
    - Si es lista vacia o None: es_todos=True, lista_deptos=[]
    - Si es lista con valores: es_todos=False, lista_deptos=lista
    """
    if not departamento or departamento == [] or departamento == "Todos":
        return [], True
    if isinstance(departamento, str):
        return [departamento], False
    return list(departamento), False


def filtrar_por_deptos(df, deptos_list, es_todos):
    """Filtra el DataFrame por lista de departamentos.
    Si es_todos, no filtra (devuelve todo).
    """
    if es_todos:
        return df
    return df[df["departamento"].isin(deptos_list)]


def label_valor(metrica, valor, es_rango=False):
    """Genera etiqueta para el eje de valores."""
    if valor == "tasa":
        if es_rango:
            return f"Tasa promedio de {metrica} (c/100k hab.)"
        return f"Tasa de {metrica} (c/100k hab.)"
    return f"Cantidad de {metrica}"
