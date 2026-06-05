"""Callbacks de graficos departamentales: generacion de todos los graficos Plotly."""

import dash
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import html, Input, Output

from config_deptos import (
    COLORES, DEFAULTS, CATEGORIAS_DELITOS, DELITOS_CON_VICTIMAS,
    formato_ar, cargar_geojson_provincia, ESCALA_MAPA,
)
from callbacks_deptos.utils import (
    filtrar_df, excluir_hijos_redundantes, excluir_padres_split,
    filtrar_anios, filtrar_periodo,
    agregar_por_departamento, label_valor, normalizar_deptos, filtrar_por_deptos,
)

# Plotly: separador decimal=coma, separador miles=punto (convencion argentina)
SEP_AR = ",."


def registrar_callbacks_graficos_deptos(app, df, codigos_delitos=None):
    """Registra todos los callbacks de graficos departamentales."""
    codigos = codigos_delitos or {}

    # Cache de GeoJSON por provincia para no recargar cada vez
    _geojson_cache = {}

    def _obtener_geojson(provincia):
        """Obtiene GeoJSON cacheado para una provincia."""
        if provincia not in _geojson_cache:
            geojson, exito = cargar_geojson_provincia(provincia)
            _geojson_cache[provincia] = (geojson, exito)
        return _geojson_cache[provincia]

    # =========================================================================
    # MAPA DE DEPARTAMENTOS
    # =========================================================================
    @app.callback(
        [
            Output("dep-grafico-mapa", "figure"),
            Output("dep-aviso-mapa", "children"),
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
    def actualizar_mapa(metrica, valor, categoria, delito, provincia,
                        departamento, anio_inicio, anio_fin):
        """Genera el mapa coropletico de departamentos."""
        provincia = provincia if provincia else DEFAULTS["provincia"]
        col = f"tasa_{metrica}" if valor == "tasa" else metrica

        df_prov = df[df["provincia"] == provincia]
        df_f = filtrar_df(df_prov, categoria, delito)
        df_f = filtrar_periodo(df_f, anio_inicio, anio_fin)

        if metrica == "victimas":
            df_f = df_f.dropna(subset=[col])

        agg = agregar_por_departamento(df_f, col, valor)

        # Agregar columna departamento_upper para matchear con GeoJSON
        if "departamento_upper" not in agg.columns:
            agg["departamento_upper"] = agg["departamento"].str.upper()

        es_rango = (
            anio_inicio is not None
            and anio_fin is not None
            and anio_inicio != anio_fin
        )
        etiq_valor = label_valor(metrica, valor, es_rango)

        geojson, exito = _obtener_geojson(provincia)

        aviso = None
        if not exito or geojson is None:
            aviso = html.Div(
                f"No se encontro el archivo GeoJSON de departamentos para {provincia}.",
                className="alert alert-warning py-1 px-2 mb-2",
                style={"fontSize": "0.85rem"},
            )
            # Retornar figura vacia
            fig = go.Figure()
            fig.update_layout(
                margin=dict(l=0, r=0, t=30, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                annotations=[dict(
                    text=f"GeoJSON no disponible para {provincia}",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=16, color="#999"),
                )],
            )
            return fig, aviso

        fig = px.choropleth(
            agg,
            geojson=geojson,
            locations="departamento_upper",
            featureidkey="properties.departamento_norm",
            color=col,
            color_continuous_scale=ESCALA_MAPA,
            hover_name="departamento",
            hover_data={col: ":.2f", "departamento_upper": False},
            labels={col: etiq_valor},
        )
        fig.update_geos(
            fitbounds="locations",
            visible=False,
        )
        fig.update_layout(
            margin=dict(l=0, r=0, t=30, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_colorbar=dict(title=etiq_valor),
            separators=SEP_AR,
        )

        return fig, aviso

    # --- Callback: click en mapa selecciona departamento ---
    @app.callback(
        Output("dep-filtro-departamento", "value", allow_duplicate=True),
        [Input("dep-grafico-mapa", "clickData")],
        [dash.dependencies.State("dep-filtro-departamento", "value")],
        prevent_initial_call=True,
    )
    def click_mapa_selecciona_depto(click_data, seleccion_actual):
        """Al hacer click en un departamento del mapa, lo agrega/quita de la seleccion."""
        if click_data and "points" in click_data:
            punto = click_data["points"][0]
            nombre_depto = None
            if "hovertext" in punto:
                nombre_depto = punto["hovertext"]
            elif "location" in punto:
                depto_upper = punto["location"]
                match = df.loc[
                    df["departamento_upper"] == depto_upper, "departamento"
                ]
                if len(match) > 0:
                    nombre_depto = match.values[0]

            if nombre_depto:
                actual = list(seleccion_actual) if seleccion_actual else []
                if nombre_depto in actual:
                    actual.remove(nombre_depto)
                else:
                    actual.append(nombre_depto)
                return actual
        from dash import no_update
        return no_update

    # =========================================================================
    # EVOLUCION TEMPORAL
    # =========================================================================
    @app.callback(
        Output("dep-grafico-evolucion", "figure"),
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
    def actualizar_evolucion(metrica, valor, categoria, delito, provincia,
                              departamento, anio_inicio, anio_fin):
        """Genera el grafico de evolucion temporal: departamento(s) vs provincia."""
        provincia = provincia if provincia else DEFAULTS["provincia"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        col = f"tasa_{metrica}" if valor == "tasa" else metrica
        df_prov = df[df["provincia"] == provincia]
        df_f = filtrar_df(df_prov, categoria, delito)
        df_f = filtrar_anios(df_f, anio_inicio, anio_fin)

        etiq_valor = label_valor(metrica, valor)

        # Promedio provincial por anio (promedio por departamento, no suma total)
        # Asi la escala es comparable con los departamentos individuales
        prov_por_depto_anio = df_f.groupby(["departamento", "anio"])[col].sum().reset_index()
        prov_por_anio = prov_por_depto_anio.groupby("anio")[col].mean().reset_index()

        fig = go.Figure()

        # Linea de promedio provincial (referencia, azul punteada)
        fig.add_trace(go.Scatter(
            x=prov_por_anio["anio"],
            y=prov_por_anio[col],
            mode="lines+markers",
            name=f"Prom. {provincia}",
            line=dict(color=COLORES["nacional"], dash="dash", width=2),
            marker=dict(size=6),
        ))

        # Lineas de departamentos seleccionados
        colores_deptos = [COLORES["mendoza"], "#3498DB", "#2ECC71", "#9B59B6",
                          "#F39C12", "#1ABC9C", "#E67E22", "#E74C3C"]
        for i, depto in enumerate(deptos_list):
            df_depto = df_f[df_f["departamento"] == depto]
            depto_por_anio = df_depto.groupby("anio")[col].sum().reset_index()
            color = colores_deptos[i % len(colores_deptos)]
            width = 3 if i == 0 else 1.5
            fig.add_trace(go.Scatter(
                x=depto_por_anio["anio"],
                y=depto_por_anio[col],
                mode="lines+markers",
                name=depto,
                line=dict(color=color, width=width),
                marker=dict(size=8 if i == 0 else 5),
            ))

        fig.update_layout(
            xaxis_title="Anio",
            yaxis_title=etiq_valor,
            legend=dict(orientation="h", yanchor="bottom", y=-0.25),
            margin=dict(l=50, r=20, t=30, b=80),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#E5E5E5", tickformat="d"),
            yaxis=dict(gridcolor="#E5E5E5"),
            hovermode="x unified",
            separators=SEP_AR,
        )

        return fig

    # =========================================================================
    # COMPARATIVA DEPARTAMENTAL
    # =========================================================================
    @app.callback(
        Output("dep-grafico-comparativa", "figure"),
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
    def actualizar_comparativa(metrica, valor, categoria, delito, provincia,
                                departamento, anio_inicio, anio_fin):
        """Genera el grafico de barras horizontales comparativo de departamentos."""
        provincia = provincia if provincia else DEFAULTS["provincia"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        col = f"tasa_{metrica}" if valor == "tasa" else metrica
        df_prov = df[df["provincia"] == provincia]
        df_f = filtrar_df(df_prov, categoria, delito)
        df_f = filtrar_periodo(df_f, anio_inicio, anio_fin)

        agg = agregar_por_departamento(df_f, col, valor)
        agg = agg.sort_values(col, ascending=True)

        # Colores: resaltar departamentos seleccionados en rojo, otros en azul
        colores_barras = [
            COLORES["mendoza"] if d in deptos_list else COLORES["acento"]
            for d in agg["departamento"]
        ]

        es_rango = (
            anio_inicio is not None
            and anio_fin is not None
            and anio_inicio != anio_fin
        )
        etiq_valor = label_valor(metrica, valor, es_rango)

        fig = go.Figure(go.Bar(
            x=agg[col],
            y=agg["departamento"],
            orientation="h",
            marker_color=colores_barras,
            text=agg[col].apply(
                lambda v: formato_ar(v, 1) if valor == "tasa" else formato_ar(v, 0)
            ),
            textposition="outside",
            hovertemplate="%{y}: %{x:,.2f}<extra></extra>",
        ))

        # Linea de promedio provincial
        promedio = agg[col].mean() if len(agg) > 0 else 0
        fig.add_vline(
            x=promedio, line_dash="dash",
            line_color=COLORES["nacional"], line_width=2,
            annotation_text=f"Promedio: {formato_ar(promedio, 1)}",
            annotation_position="top right",
        )

        fig.update_layout(
            xaxis_title=etiq_valor,
            yaxis_title="",
            margin=dict(l=180, r=80, t=30, b=50),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#E5E5E5"),
            height=max(400, len(agg) * 25),
            separators=SEP_AR,
        )

        return fig

    # =========================================================================
    # TOP DELITOS
    # =========================================================================
    @app.callback(
        [
            Output("dep-grafico-top-delitos", "figure"),
            Output("dep-titulo-top-delitos", "children"),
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
            Input("dep-selector-top-delitos", "value"),
        ],
    )
    def actualizar_top_delitos(metrica, valor, categoria, delito, provincia,
                                departamento, anio_inicio, anio_fin, top_n):
        """Genera el grafico de detalle por delito, respetando la categoria."""
        provincia = provincia if provincia else DEFAULTS["provincia"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        col = f"tasa_{metrica}" if valor == "tasa" else metrica

        df_prov = df[df["provincia"] == provincia]
        df_prov = filtrar_por_deptos(df_prov, deptos_list, es_todos)

        # Filtrar por categoria/delito (dedup incluido) y por periodo.
        df_f = filtrar_df(df_prov, categoria, delito)
        df_f = filtrar_periodo(df_f, anio_inicio, anio_fin)

        if metrica == "victimas":
            df_f = df_f.dropna(subset=[col])

        # Para tasas: promediar entre anios; para cantidades: sumar
        if valor == "tasa":
            por_anio = df_f.groupby(["delito", "anio"])[col].sum().reset_index()
            agg = por_anio.groupby("delito")[col].mean().reset_index()
        else:
            agg = df_f.groupby("delito")[col].sum().reset_index()

        # Top N o todos
        if top_n and top_n > 0:
            agg = agg.nlargest(top_n, col).sort_values(col, ascending=True)
            detalle = f"Top {top_n}"
        else:
            agg = agg.sort_values(col, ascending=True)
            detalle = "todos"

        # Nombre con codigo SNIC
        def _nombre_con_codigo(delito):
            cod = codigos.get(delito, "")
            prefijo = f"{cod} - " if cod else ""
            nombre = delito if len(delito) <= 40 else delito[:40] + "..."
            return f"{prefijo}{nombre}"

        agg["delito_label"] = agg["delito"].apply(_nombre_con_codigo)

        es_rango = (
            anio_inicio is not None
            and anio_fin is not None
            and anio_inicio != anio_fin
        )
        etiq_valor = label_valor(metrica, valor, es_rango)

        fig = go.Figure(go.Bar(
            x=agg[col],
            y=agg["delito_label"],
            orientation="h",
            marker_color=COLORES["acento"],
            text=agg[col].apply(
                lambda v: formato_ar(v, 1) if valor == "tasa" else formato_ar(v, 0)
            ),
            textposition="outside",
            hovertemplate="%{y}<br>" + f"{etiq_valor}: " + "%{x:,.2f}<extra></extra>",
        ))

        n_barras = len(agg)
        altura = max(400, n_barras * 22)

        fig.update_layout(
            xaxis_title=etiq_valor,
            yaxis_title="",
            margin=dict(l=280, r=60, t=10, b=50),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#E5E5E5"),
            height=altura,
            separators=SEP_AR,
        )

        if es_todos:
            label_ambito = f"{provincia} (todos los deptos.)"
        elif len(deptos_list) == 1:
            label_ambito = f"{deptos_list[0]}, {provincia}"
        else:
            label_ambito = f"{len(deptos_list)} deptos., {provincia}"
        cat_txt = f" — {categoria}" if categoria and categoria != "Todas" else ""
        titulo_completo = f"Detalle por delito{cat_txt} ({detalle}) — {label_ambito}"

        return fig, titulo_completo

    # =========================================================================
    # GENERO
    # =========================================================================
    @app.callback(
        Output("dep-grafico-genero", "figure"),
        [
            Input("dep-filtro-categoria", "value"),
            Input("dep-filtro-delito", "value"),
            Input("dep-filtro-provincia", "value"),
            Input("dep-filtro-departamento", "value"),
            Input("dep-filtro-anio-inicio", "value"),
            Input("dep-filtro-anio-fin", "value"),
        ],
    )
    def actualizar_genero(categoria, delito, provincia, departamento,
                           anio_inicio, anio_fin):
        """Genera el grafico de dona de victimas por genero."""
        provincia = provincia if provincia else DEFAULTS["provincia"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        df_prov = df[df["provincia"] == provincia]
        df_prov = filtrar_por_deptos(df_prov, deptos_list, es_todos)

        df_f = filtrar_df(df_prov, categoria, delito)
        df_f = filtrar_periodo(df_f, anio_inicio, anio_fin)
        df_f = df_f[df_f["tiene_victimas"]] if "tiene_victimas" in df_f.columns else df_f

        masc = df_f["victimas_masc"].sum() if "victimas_masc" in df_f.columns else 0
        fem = df_f["victimas_fem"].sum() if "victimas_fem" in df_f.columns else 0
        total_victimas = df_f["victimas"].sum() if "victimas" in df_f.columns else 0

        # Convertir NaN a 0
        masc = 0 if (masc is None or pd.isna(masc)) else int(masc)
        fem = 0 if (fem is None or pd.isna(fem)) else int(fem)
        total_victimas = 0 if (total_victimas is None or pd.isna(total_victimas)) else int(total_victimas)

        # Calcular "sin dato" como la diferencia
        sd = max(0, total_victimas - masc - fem)

        if masc + fem > 0:
            labels = ["Masculino", "Femenino", "Sin dato"]
            values = [masc, fem, sd]
            colors = [COLORES["primario"], COLORES["arena"], "#BDC3C7"]
        else:
            labels = ["Sin datos de genero"]
            values = [1]
            colors = ["#BDC3C7"]

        fig = go.Figure(go.Pie(
            labels=labels,
            values=values,
            hole=0.5,
            marker_colors=colors,
            textinfo="label+percent",
            textposition="outside",
            hovertemplate="%{label}: %{value:,}<br>%{percent}<extra></extra>",
        ))

        total = total_victimas if (masc + fem > 0) else 0
        fig.update_layout(
            margin=dict(l=20, r=20, t=30, b=30),
            paper_bgcolor="rgba(0,0,0,0)",
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.15),
            annotations=[dict(
                text=formato_ar(total, 0) if total > 0 else "Sin datos",
                x=0.5, y=0.5, font_size=20,
                showarrow=False,
            )],
            separators=SEP_AR,
        )

        return fig

    # =========================================================================
    # VARIACION INTERANUAL
    # =========================================================================
    @app.callback(
        Output("dep-grafico-variacion", "figure"),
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
    def actualizar_variacion(metrica, valor, categoria, delito, provincia,
                              departamento, anio_inicio, anio_fin):
        """Genera el grafico de variacion interanual."""
        provincia = provincia if provincia else DEFAULTS["provincia"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        col = f"tasa_{metrica}" if valor == "tasa" else metrica
        df_prov = df[df["provincia"] == provincia]
        df_f = filtrar_df(df_prov, categoria, delito)
        df_f = filtrar_anios(df_f, anio_inicio, anio_fin)

        df_sel = filtrar_por_deptos(df_f, deptos_list, es_todos)
        agg = df_sel.groupby("anio")[col].sum().reset_index().sort_values("anio")

        # Calcular variacion interanual
        agg["variacion"] = agg[col].pct_change() * 100

        # Eliminar primer anio (sin variacion)
        agg = agg.dropna(subset=["variacion"])

        colores_barras = [
            COLORES["positivo"] if v < 0 else COLORES["negativo"]
            for v in agg["variacion"]
        ]

        etiq_valor = label_valor(metrica, valor)

        fig = go.Figure(go.Bar(
            x=agg["anio"],
            y=agg["variacion"],
            marker_color=colores_barras,
            text=agg["variacion"].apply(
                lambda v: f"{formato_ar(v, 1, signo=True)}%"
            ),
            textposition="outside",
            hovertemplate="Anio %{x}<br>Variacion: %{y:+.1f}%<extra></extra>",
        ))

        fig.add_hline(y=0, line_color="#333", line_width=1)

        fig.update_layout(
            xaxis_title="Anio",
            yaxis_title="Variacion (%)",
            margin=dict(l=50, r=20, t=30, b=50),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#E5E5E5", dtick=1, tickformat="d"),
            yaxis=dict(gridcolor="#E5E5E5"),
            separators=SEP_AR,
        )

        return fig

    # =========================================================================
    # PERFIL DELICTIVO (departamento vs provincia)
    # =========================================================================
    @app.callback(
        [
            Output("dep-grafico-perfil", "figure"),
            Output("dep-titulo-perfil-delictivo", "children"),
        ],
        [
            Input("dep-filtro-provincia", "value"),
            Input("dep-filtro-departamento", "value"),
            Input("dep-filtro-anio-inicio", "value"),
            Input("dep-filtro-anio-fin", "value"),
        ],
    )
    def actualizar_perfil(provincia, departamento, anio_inicio, anio_fin):
        """Genera el grafico de perfil delictivo: departamento(s) vs provincia."""
        provincia = provincia if provincia else DEFAULTS["provincia"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        df_prov = df[df["provincia"] == provincia]
        df_f = filtrar_periodo(df_prov, anio_inicio, anio_fin)

        categorias = list(CATEGORIAS_DELITOS.keys())

        valores_depto = []
        valores_prov = []
        for cat in categorias:
            delitos_cat = CATEGORIAS_DELITOS[cat]
            # Acotar por categoria y RECIEN AHI deduplicar padre/hijo (igual que
            # el radar provincial): asi las categorias armadas con sub-codigos
            # (Estafas, Trata, Armas) no desaparecen ni se cuentan doble.
            df_cat = excluir_hijos_redundantes(
                excluir_padres_split(df_f[df_f["delito"].isin(delitos_cat)])
            )

            # Provincia: sumar tasa_hechos por anio, luego promediar
            prov_por_anio = df_cat.groupby("anio")["tasa_hechos"].sum()
            val_prov = prov_por_anio.mean() if len(prov_por_anio) > 0 else 0
            valores_prov.append(val_prov)

            if es_todos:
                valores_depto.append(val_prov)
            else:
                df_sel = filtrar_por_deptos(df_cat, deptos_list, False)
                depto_por_anio = df_sel.groupby("anio")["tasa_hechos"].sum()
                val_depto = depto_por_anio.mean() if len(depto_por_anio) > 0 else 0
                valores_depto.append(val_depto)

        # Ordenar categorias por valor del departamento (ascendente para barras horizontales)
        datos = sorted(
            zip(categorias, valores_depto, valores_prov),
            key=lambda x: x[1], reverse=False,
        )
        categorias_ord = [d[0] for d in datos]
        vals_depto = [d[1] for d in datos]
        vals_prov = [d[2] for d in datos]

        if es_todos:
            label_depto = "Todos los deptos."
        elif len(deptos_list) == 1:
            label_depto = deptos_list[0]
        else:
            label_depto = f"{len(deptos_list)} deptos."

        fig = go.Figure()

        # Barras provincia (azul, atras)
        fig.add_trace(go.Bar(
            x=vals_prov,
            y=categorias_ord,
            orientation="h",
            marker_color=COLORES["nacional"],
            name=f"Prov. {provincia}",
            text=[formato_ar(v, 1) for v in vals_prov],
            textposition="outside",
            hovertemplate=(
                "%{y}<br>Prov. " + provincia + ": %{x:,.1f} c/100k<extra></extra>"
            ),
        ))

        # Barras departamento (roja, adelante)
        fig.add_trace(go.Bar(
            x=vals_depto,
            y=categorias_ord,
            orientation="h",
            marker_color=COLORES["mendoza"],
            name=label_depto,
            text=[formato_ar(v, 1) for v in vals_depto],
            textposition="outside",
            hovertemplate=(
                "%{y}<br>" + label_depto + ": %{x:,.1f} c/100k<extra></extra>"
            ),
        ))

        fig.update_layout(
            barmode="group",
            xaxis_title="Tasa promedio (c/100k hab.)",
            yaxis_title="",
            margin=dict(l=200, r=60, t=10, b=50),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#E5E5E5"),
            legend=dict(
                orientation="h", yanchor="bottom", y=-0.2,
                xanchor="center", x=0.5,
            ),
            separators=SEP_AR,
        )

        titulo_perfil = f"Perfil Delictivo: {label_depto} vs Prov. {provincia}"
        return fig, titulo_perfil
