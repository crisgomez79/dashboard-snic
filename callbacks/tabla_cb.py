"""Callbacks de tabla y exportación."""

import io
import re
import pandas as pd
from dash import Input, Output, State, dcc, no_update
from config import CATEGORIAS_DELITOS, DELITOS_CON_VICTIMAS, PROVINCIA_PRINCIPAL, formato_ar
from callbacks.utils import excluir_hijos_redundantes, excluir_padres_split


def _sort_key_codigo(cod):
    """Genera una tupla de ordenamiento para códigos de delito.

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


def registrar_callbacks_tabla(app, df, df_nacional=None, codigos_delitos=None):
    """Registra los callbacks de tabla y exportación."""
    codigos = codigos_delitos or {}

    # Construir mapeo inverso: nombre_delito -> cod_delito
    # Para delitos con mismo nombre y distinto código, el DataFrame ya tiene cod_delito
    tiene_cod = "cod_delito" in df.columns

    @app.callback(
        [
            Output("tabla-datos", "columns"),
            Output("tabla-datos", "data"),
        ],
        [
            Input("filtro-metrica", "value"),
            Input("filtro-valor", "value"),
            Input("filtro-categoria", "value"),
            Input("filtro-delito", "value"),
            Input("filtro-provincia", "value"),
            Input("filtro-anio-inicio", "value"),
            Input("filtro-anio-fin", "value"),
        ],
    )
    def actualizar_tabla(metrica, valor, categoria, delito, provincia,
                         anio_inicio, anio_fin):
        """Actualiza la tabla de datos detallada."""
        import numpy as np
        prov = provincia if provincia else PROVINCIA_PRINCIPAL
        anio_fin = anio_fin if anio_fin else df["anio"].max()
        anio_inicio = anio_inicio if anio_inicio else anio_fin
        es_rango = anio_inicio != anio_fin
        es_total_pais = (prov == "Total País")

        # Columnas de agrupación: usar cod_delito si existe para separar
        # padre e hijos con mismo nombre (ej: cod 21 y 21_7)
        group_cols = ["cod_delito", "delito"] if tiene_cod else ["delito"]

        # --- Total País: usar datos nacionales reales ---
        if es_total_pais and df_nacional is not None and len(df_nacional) > 0:
            agg = _agregar_nacional(df_nacional, anio_inicio, anio_fin,
                                     categoria, delito, es_rango)
        else:
            # --- Provincia individual ---
            if es_total_pais:
                df_f = df[
                    (df["anio"] >= anio_inicio)
                    & (df["anio"] <= anio_fin)
                ]
            else:
                df_f = df[
                    (df["provincia"] == prov)
                    & (df["anio"] >= anio_inicio)
                    & (df["anio"] <= anio_fin)
                ]

            if delito and delito != "Todos":
                delito_limpio = delito.replace(" (sin víctimas)", "")
                df_f = df_f[df_f["delito"] == delito_limpio]
            else:
                if categoria and categoria != "Todas":
                    delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
                    df_f = excluir_padres_split(df_f[df_f["delito"].isin(delitos_cat)])
            df_f = excluir_hijos_redundantes(df_f)

            if es_rango:
                # Para rangos: cantidades se suman, tasas se promedian por año
                agg_cant = df_f.groupby(group_cols).agg(
                    hechos=("hechos", "sum"),
                    victimas=("victimas", "sum"),
                    victimas_masc=("victimas_masc", "sum"),
                    victimas_fem=("victimas_fem", "sum"),
                    victimas_sd=("victimas_sd", "sum"),
                ).reset_index()

                # Tasas: sumar por delito+año, luego promediar entre años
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
                # Año único: sumar directamente
                agg = df_f.groupby(group_cols).agg(
                    hechos=("hechos", "sum"),
                    tasa_hechos=("tasa_hechos", "sum"),
                    victimas=("victimas", "sum"),
                    tasa_victimas=("tasa_victimas", "sum"),
                    victimas_masc=("victimas_masc", "sum"),
                    victimas_fem=("victimas_fem", "sum"),
                    victimas_sd=("victimas_sd", "sum"),
                ).reset_index()

        # Asegurar columna cod_delito
        if "cod_delito" not in agg.columns:
            agg["cod_delito"] = agg["delito"].map(codigos).fillna("")

        # Ordenar por código numérico (1, 1_1, 1_2, 2, ..., 11, 11_1, ..., 32)
        agg["_sort"] = agg["cod_delito"].apply(_sort_key_codigo)
        agg = agg.sort_values("_sort").drop(columns=["_sort"])

        # Formatear columnas (formato argentino: punto=miles, coma=decimales)
        tabla = pd.DataFrame()
        tabla["Código"] = agg["cod_delito"].astype(str).replace("nan", "")
        tabla["Delito"] = agg["delito"]
        tabla["Hechos"] = agg["hechos"].apply(
            lambda x: formato_ar(int(x), 0) if pd.notna(x) else "—"
        )
        col_tasa_h = "Tasa Prom. Hechos" if es_rango else "Tasa Hechos"
        tabla[col_tasa_h] = agg["tasa_hechos"].apply(
            lambda x: formato_ar(x, 2) if pd.notna(x) else "—"
        )

        # Víctimas: mostrar "—" si el delito no tiene víctimas
        tabla["Víctimas"] = agg.apply(
            lambda row: formato_ar(int(row['victimas']), 0)
            if row["delito"] in DELITOS_CON_VICTIMAS and pd.notna(row["victimas"])
            else "—", axis=1
        )
        col_tasa_v = "Tasa Prom. Víctimas" if es_rango else "Tasa Víctimas"
        tabla[col_tasa_v] = agg.apply(
            lambda row: formato_ar(row['tasa_victimas'], 2)
            if row["delito"] in DELITOS_CON_VICTIMAS and pd.notna(row["tasa_victimas"])
            else "—", axis=1
        )
        tabla["Víct. Masc."] = agg.apply(
            lambda row: formato_ar(int(row['victimas_masc']), 0)
            if row["delito"] in DELITOS_CON_VICTIMAS and pd.notna(row["victimas_masc"])
            else "—", axis=1
        )
        tabla["Víct. Fem."] = agg.apply(
            lambda row: formato_ar(int(row['victimas_fem']), 0)
            if row["delito"] in DELITOS_CON_VICTIMAS and pd.notna(row["victimas_fem"])
            else "—", axis=1
        )

        columns = [{"name": col, "id": col} for col in tabla.columns]
        data = tabla.to_dict("records")

        return columns, data

    @app.callback(
        Output("download-excel", "data"),
        [Input("btn-export-excel", "n_clicks")],
        [
            State("filtro-metrica", "value"),
            State("filtro-valor", "value"),
            State("filtro-categoria", "value"),
            State("filtro-delito", "value"),
            State("filtro-provincia", "value"),
            State("filtro-anio-inicio", "value"),
            State("filtro-anio-fin", "value"),
        ],
        prevent_initial_call=True,
    )
    def exportar_excel(n_clicks, metrica, valor, categoria, delito,
                        provincia, anio_inicio, anio_fin):
        """Exporta los datos filtrados a Excel."""
        if not n_clicks:
            return no_update

        prov = provincia if provincia else PROVINCIA_PRINCIPAL

        # Filtrar datos
        df_f = df.copy()
        if prov and prov != "Total País":
            df_f = df_f[df_f["provincia"] == prov]
        if anio_inicio:
            df_f = df_f[df_f["anio"] >= anio_inicio]
        if anio_fin:
            df_f = df_f[df_f["anio"] <= anio_fin]

        if delito and delito != "Todos":
            delito_limpio = delito.replace(" (sin víctimas)", "")
            df_f = df_f[df_f["delito"] == delito_limpio]
        else:
            if categoria and categoria != "Todas":
                delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
                df_f = excluir_padres_split(df_f[df_f["delito"].isin(delitos_cat)])
        df_f = excluir_hijos_redundantes(df_f)

        # Ordenar por código
        if tiene_cod:
            df_f = df_f.copy()
            df_f["_sort"] = df_f["cod_delito"].apply(_sort_key_codigo)
            df_f = df_f.sort_values(["_sort", "anio"]).drop(columns=["_sort"])

        # Preparar DataFrame de exportación
        cols_export = ["provincia", "anio", "delito", "categoria",
                       "hechos", "tasa_hechos", "victimas", "tasa_victimas",
                       "victimas_masc", "victimas_fem", "victimas_sd"]
        if tiene_cod:
            cols_export = ["cod_delito"] + cols_export

        export = df_f[[c for c in cols_export if c in df_f.columns]].copy()

        nombres = []
        if tiene_cod:
            nombres.append("Código")
        nombres.extend([
            "Provincia", "Año", "Delito", "Categoría",
            "Hechos", "Tasa Hechos", "Víctimas", "Tasa Víctimas",
            "Víct. Masculino", "Víct. Femenino", "Víct. Sin Dato",
        ])
        export.columns = nombres[:len(export.columns)]

        # Escribir a buffer
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            export.to_excel(writer, index=False, sheet_name="Datos SNIC")

            # Formatear encabezados
            workbook = writer.book
            worksheet = writer.sheets["Datos SNIC"]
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

        nombre = f"SNIC_{prov}_{anio_inicio or ''}-{anio_fin or ''}.xlsx"

        return dcc.send_bytes(output.getvalue(), nombre)


def _agregar_nacional(df_nacional, anio_inicio, anio_fin, categoria, delito, es_rango):
    """Agrega datos nacionales para la tabla cuando se selecciona Total País."""
    import numpy as np

    tiene_cod_nac = "cod_delito" in df_nacional.columns
    group_cols = ["cod_delito", "delito"] if tiene_cod_nac else ["delito"]

    # Filtrar por años y excluir el total general
    df_nac = df_nacional[
        (df_nacional["anio"] >= anio_inicio) &
        (df_nacional["anio"] <= anio_fin) &
        (df_nacional["delito"] != "__TOTAL__")
    ]

    # Filtrar por delito o categoría
    if delito and delito != "Todos":
        delito_limpio = delito.replace(" (sin víctimas)", "")
        df_nac = df_nac[df_nac["delito"] == delito_limpio]
    else:
        if categoria and categoria != "Todas":
            delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
            df_nac = excluir_padres_split(df_nac[df_nac["delito"].isin(delitos_cat)])
    df_nac = excluir_hijos_redundantes(df_nac)

    if len(df_nac) == 0:
        return pd.DataFrame(columns=["cod_delito", "delito", "hechos", "tasa_hechos",
                                      "victimas", "tasa_victimas",
                                      "victimas_masc", "victimas_fem", "victimas_sd"])

    if es_rango:
        agg_cant = df_nac.groupby(group_cols).agg(
            hechos=("hechos", "sum"),
            victimas=("victimas", "sum"),
        ).reset_index()

        tasas_anio = df_nac.groupby(group_cols + ["anio"]).agg(
            tasa_hechos=("tasa_hechos", "sum"),
            tasa_victimas=("tasa_victimas", "sum"),
        ).reset_index()
        agg_tasas = tasas_anio.groupby(group_cols).agg(
            tasa_hechos=("tasa_hechos", "mean"),
            tasa_victimas=("tasa_victimas", "mean"),
        ).reset_index()

        agg = agg_cant.merge(agg_tasas, on=group_cols, how="left")
    else:
        agg = df_nac.groupby(group_cols).agg(
            hechos=("hechos", "sum"),
            tasa_hechos=("tasa_hechos", "sum"),
            victimas=("victimas", "sum"),
            tasa_victimas=("tasa_victimas", "sum"),
        ).reset_index()

    # El Excel nacional no tiene desglose por género, poner NaN
    for col in ["victimas_masc", "victimas_fem", "victimas_sd"]:
        if col not in agg.columns:
            agg[col] = np.nan

    if "cod_delito" not in agg.columns:
        agg["cod_delito"] = ""

    return agg
