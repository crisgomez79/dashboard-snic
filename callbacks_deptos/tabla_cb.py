"""Callbacks de tabla y exportacion - Dashboard departamental."""

import io
import re
import pandas as pd
from dash import Input, Output, State, dcc
from config_deptos import (
    CATEGORIAS_DELITOS, DELITOS_CON_VICTIMAS, DEFAULTS, formato_ar,
)
from callbacks_deptos.utils import (
    normalizar_deptos, filtrar_por_deptos,
    excluir_hijos_redundantes, excluir_padres_split,
)


def _sort_key_codigo(cod):
    """Genera una tupla de ordenamiento para codigos de delito.

    Ejemplos: '1' -> (1, 0), '11_5' -> (11, 5), '21_7' -> (21, 7), '' -> (999, 0).
    """
    if not cod or str(cod) in ("", "nan"):
        return (999, 0)
    partes = str(cod).split("_")
    try:
        principal = int(partes[0])
        sub = int(partes[1]) if len(partes) > 1 else 0
        return (principal, sub)
    except ValueError:
        return (999, 0)


def registrar_callbacks_tabla_deptos(app, df, codigos_delitos=None):
    """Registra los callbacks de tabla y exportacion departamental."""
    codigos = codigos_delitos or {}
    tiene_cod = "cod_delito" in df.columns

    @app.callback(
        [
            Output("dep-tabla-datos", "columns"),
            Output("dep-tabla-datos", "data"),
        ],
        [
            Input("dep-filtro-metrica", "value"),
            Input("dep-filtro-valor", "value"),
            Input("dep-filtro-categoria", "value"),
            Input("dep-filtro-delito", "value"),
            Input("dep-filtro-provincia", "value"),
            Input("dep-filtro-departamento", "value"),
            Input("dep-filtro-anio-inicio", "value"),
            Input("dep-filtro-anio-fin", "value"),
        ],
    )
    def actualizar_tabla(metrica, valor, categoria, delito, provincia,
                         departamento, anio_inicio, anio_fin):
        """Actualiza la tabla de datos detallada."""
        import numpy as np

        provincia = provincia if provincia else DEFAULTS["provincia"]
        departamento = departamento if departamento else DEFAULTS["departamento"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        anio_fin = anio_fin if anio_fin else df["anio"].max()
        anio_inicio = anio_inicio if anio_inicio else anio_fin
        es_rango = anio_inicio != anio_fin

        # Columnas de agrupacion
        group_cols = ["cod_delito", "delito"] if tiene_cod else ["delito"]

        # Filtrar por provincia
        df_f = df[
            (df["provincia"] == provincia)
            & (df["anio"] >= anio_inicio)
            & (df["anio"] <= anio_fin)
        ]

        # Filtrar por departamento
        df_f = filtrar_por_deptos(df_f, deptos_list, es_todos)

        # Filtrar por delito/categoria
        if delito and delito != "Todos":
            delito_limpio = delito.replace(" (sin victimas)", "")
            df_f = df_f[df_f["delito"] == delito_limpio]
        else:
            if categoria and categoria != "Todas":
                delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
                df_f = excluir_padres_split(df_f[df_f["delito"].isin(delitos_cat)])
        # Deduplicar padre/hijo SIEMPRE (igual que la tabla provincial): en 'Todos'
        # deja el padre consolidado; en categorias de hijos los suma. Antes no se
        # deduplicaba nada aca y se contaba doble (padre + hijos).
        df_f = excluir_hijos_redundantes(df_f)

        if es_rango:
            # Para rangos: cantidades se suman, tasas se promedian por anio
            agg_cant = df_f.groupby(group_cols).agg(
                hechos=("hechos", "sum"),
                victimas=("victimas", "sum"),
                victimas_masc=("victimas_masc", "sum"),
                victimas_fem=("victimas_fem", "sum"),
                victimas_sd=("victimas_sd", "sum") if "victimas_sd" in df_f.columns else ("victimas", lambda x: 0),
            ).reset_index()

            # Tasas: sumar por delito+anio, luego promediar entre anios
            tasas_anio = df_f.groupby(group_cols + ["anio"]).agg(
                tasa_hechos=("tasa_hechos", "sum"),
                tasa_victimas=("tasa_victimas", "sum"),
            ).reset_index()
            agg_tasas = tasas_anio.groupby(group_cols).agg(
                tasa_hechos=("tasa_hechos", "mean"),
                tasa_victimas=("tasa_victimas", "mean"),
            ).reset_index()

            agg = agg_cant.merge(agg_tasas, on=group_cols, how="left")
        else:
            agg_cols = {
                "hechos": ("hechos", "sum"),
                "tasa_hechos": ("tasa_hechos", "sum"),
                "victimas": ("victimas", "sum"),
                "tasa_victimas": ("tasa_victimas", "sum"),
                "victimas_masc": ("victimas_masc", "sum"),
                "victimas_fem": ("victimas_fem", "sum"),
            }
            if "victimas_sd" in df_f.columns:
                agg_cols["victimas_sd"] = ("victimas_sd", "sum")

            agg = df_f.groupby(group_cols).agg(**agg_cols).reset_index()

        if len(agg) == 0:
            return [], []

        # Asegurar columna cod_delito
        if "cod_delito" not in agg.columns:
            agg["cod_delito"] = agg["delito"].map(codigos).fillna("")

        # Asegurar columnas de genero
        for c in ["victimas_masc", "victimas_fem", "victimas_sd"]:
            if c not in agg.columns:
                agg[c] = np.nan

        # Ordenar por codigo numerico
        agg["_sort"] = agg["cod_delito"].apply(_sort_key_codigo)
        agg = agg.sort_values("_sort").drop(columns=["_sort"])

        # Formatear columnas (formato argentino)
        tabla = pd.DataFrame()
        tabla["Codigo"] = agg["cod_delito"].astype(str).replace("nan", "")
        tabla["Delito"] = agg["delito"]
        tabla["Hechos"] = agg["hechos"].apply(
            lambda x: formato_ar(int(x), 0) if pd.notna(x) else "—"
        )
        col_tasa_h = "Tasa Prom. Hechos" if es_rango else "Tasa Hechos"
        tabla[col_tasa_h] = agg["tasa_hechos"].apply(
            lambda x: formato_ar(x, 2) if pd.notna(x) else "—"
        )

        # Victimas: mostrar "—" si el delito no tiene victimas
        tabla["Victimas"] = agg.apply(
            lambda row: formato_ar(int(row["victimas"]), 0)
            if row["delito"] in DELITOS_CON_VICTIMAS and pd.notna(row["victimas"])
            else "—", axis=1
        )
        col_tasa_v = "Tasa Prom. Victimas" if es_rango else "Tasa Victimas"
        tabla[col_tasa_v] = agg.apply(
            lambda row: formato_ar(row["tasa_victimas"], 2)
            if row["delito"] in DELITOS_CON_VICTIMAS and pd.notna(row["tasa_victimas"])
            else "—", axis=1
        )
        tabla["Vict. Masc."] = agg.apply(
            lambda row: formato_ar(int(row["victimas_masc"]), 0)
            if row["delito"] in DELITOS_CON_VICTIMAS and pd.notna(row["victimas_masc"])
            else "—", axis=1
        )
        tabla["Vict. Fem."] = agg.apply(
            lambda row: formato_ar(int(row["victimas_fem"]), 0)
            if row["delito"] in DELITOS_CON_VICTIMAS and pd.notna(row["victimas_fem"])
            else "—", axis=1
        )

        columns = [{"name": c, "id": c} for c in tabla.columns]
        data = tabla.to_dict("records")

        return columns, data

    @app.callback(
        Output("dep-download-excel", "data"),
        [Input("dep-btn-export-excel", "n_clicks")],
        [
            State("dep-filtro-metrica", "value"),
            State("dep-filtro-valor", "value"),
            State("dep-filtro-categoria", "value"),
            State("dep-filtro-delito", "value"),
            State("dep-filtro-provincia", "value"),
            State("dep-filtro-departamento", "value"),
            State("dep-filtro-anio-inicio", "value"),
            State("dep-filtro-anio-fin", "value"),
        ],
        prevent_initial_call=True,
    )
    def exportar_excel(n_clicks, metrica, valor, categoria, delito,
                        provincia, departamento, anio_inicio, anio_fin):
        """Exporta los datos filtrados a Excel."""
        if not n_clicks:
            from dash import no_update
            return no_update

        provincia = provincia if provincia else DEFAULTS["provincia"]
        departamento = departamento if departamento else DEFAULTS["departamento"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        # Filtrar datos
        df_f = df[df["provincia"] == provincia].copy()

        df_f = filtrar_por_deptos(df_f, deptos_list, es_todos)

        if anio_inicio:
            df_f = df_f[df_f["anio"] >= anio_inicio]
        if anio_fin:
            df_f = df_f[df_f["anio"] <= anio_fin]

        if delito and delito != "Todos":
            delito_limpio = delito.replace(" (sin victimas)", "")
            df_f = df_f[df_f["delito"] == delito_limpio]
        else:
            if categoria and categoria != "Todas":
                delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
                df_f = excluir_padres_split(df_f[df_f["delito"].isin(delitos_cat)])
        # Deduplicar padre/hijo SIEMPRE (igual que la tabla provincial): en 'Todos'
        # deja el padre consolidado; en categorias de hijos los suma. Antes no se
        # deduplicaba nada aca y se contaba doble (padre + hijos).
        df_f = excluir_hijos_redundantes(df_f)

        # Ordenar por codigo
        if tiene_cod:
            df_f = df_f.copy()
            df_f["_sort"] = df_f["cod_delito"].apply(_sort_key_codigo)
            df_f = df_f.sort_values(["_sort", "anio"]).drop(columns=["_sort"])

        # Preparar DataFrame de exportacion
        cols_export = [
            "provincia", "departamento", "anio", "delito", "categoria",
            "hechos", "tasa_hechos", "victimas", "tasa_victimas",
            "victimas_masc", "victimas_fem",
        ]
        if tiene_cod:
            cols_export = ["cod_delito"] + cols_export
        if "victimas_sd" in df_f.columns:
            cols_export.append("victimas_sd")

        export = df_f[[c for c in cols_export if c in df_f.columns]].copy()

        nombres = []
        if tiene_cod:
            nombres.append("Codigo")
        nombres.extend([
            "Provincia", "Departamento", "Anio", "Delito", "Categoria",
            "Hechos", "Tasa Hechos", "Victimas", "Tasa Victimas",
            "Vict. Masculino", "Vict. Femenino",
        ])
        if "victimas_sd" in df_f.columns:
            nombres.append("Vict. Sin Dato")
        export.columns = nombres[:len(export.columns)]

        # Escribir a buffer
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            export.to_excel(writer, index=False, sheet_name="Datos SNIC Deptos")

            # Formatear encabezados
            workbook = writer.book
            worksheet = writer.sheets["Datos SNIC Deptos"]
            header_format = workbook.add_format({
                "bold": True,
                "bg_color": "#000F9F",
                "font_color": "white",
                "border": 1,
            })
            for col_num, value in enumerate(export.columns):
                worksheet.write(0, col_num, value, header_format)
                worksheet.set_column(col_num, col_num, 18)

        output.seek(0)

        if es_todos:
            label_depto = "Todos"
        elif len(deptos_list) == 1:
            label_depto = deptos_list[0]
        else:
            label_depto = f"{len(deptos_list)}_deptos"
        nombre = (
            f"SNIC_{provincia}_{label_depto}_{anio_inicio or ''}-{anio_fin or ''}.xlsx"
        )

        return dcc.send_bytes(output.getvalue(), nombre)
