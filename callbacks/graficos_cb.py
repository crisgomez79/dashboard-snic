"""Callbacks de gráficos: generación de todos los gráficos Plotly."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import html, Input, Output, no_update

from config import (
    COLORES, PROVINCIA_PRINCIPAL, CATEGORIAS_DELITOS,
    DELITOS_CON_VICTIMAS, formato_ar, ESCALA_MAPA,
    DASHBOARD_DEPTOS_URL,
)
from callbacks.utils import (
    filtrar_df, excluir_subcodigos, excluir_hijos_redundantes, excluir_padres_split,
    filtrar_anios, filtrar_periodo,
    agregar_por_provincia, label_valor, obtener_serie_nacional,
    obtener_delitos_nacional,
)

# Plotly: separador decimal=coma, separador miles=punto (convención argentina)
SEP_AR = ",."
from layouts.mapa import cargar_geojson


def registrar_callbacks_graficos(app, df, codigos_delitos=None, df_nacional=None):
    """Registra todos los callbacks de gráficos."""
    codigos = codigos_delitos or {}

    geojson, geojson_es_fallback = cargar_geojson()

    @app.callback(
        Output("aviso-mapa", "children"),
        Input("filtro-metrica", "value"),  # trigger al inicio
    )
    def mostrar_aviso_mapa(_):
        """Muestra aviso si el GeoJSON real no está disponible."""
        if geojson_es_fallback:
            return html.Div(
                "Mapa simplificado: no se encontró el archivo GeoJSON de provincias.",
                className="alert alert-warning py-1 px-2 mb-2",
                style={"fontSize": "0.85rem"},
            )
        return None

    @app.callback(
        Output("grafico-mapa", "figure"),
        [
            Input("filtro-metrica", "value"),
            Input("filtro-valor", "value"),
            Input("filtro-categoria", "value"),
            Input("filtro-delito", "value"),
            Input("filtro-anio-inicio", "value"),
            Input("filtro-anio-fin", "value"),
            Input("filtro-provincia", "value"),
        ],
    )
    def actualizar_mapa(metrica, valor, categoria, delito, anio_inicio, anio_fin, provincia):
        """Genera el mapa coroplético."""
        col = f"tasa_{metrica}" if valor == "tasa" else metrica
        df_f = filtrar_df(df, categoria, delito)
        df_f = filtrar_periodo(df_f, anio_inicio, anio_fin)

        if metrica == "victimas":
            df_f = df_f.dropna(subset=[col])

        agg = agregar_por_provincia(df_f, col, valor)

        es_rango = anio_inicio is not None and anio_fin is not None and anio_inicio != anio_fin
        etiq_valor = label_valor(metrica, valor, es_rango)

        fig = px.choropleth(
            agg,
            geojson=geojson,
            locations="provincia",
            featureidkey="properties.nombre",
            color=col,
            color_continuous_scale=ESCALA_MAPA,
            hover_name="provincia",
            hover_data={col: ":.2f"},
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

        return fig

    @app.callback(
        Output("grafico-evolucion", "figure"),
        [
            Input("filtro-metrica", "value"),
            Input("filtro-valor", "value"),
            Input("filtro-categoria", "value"),
            Input("filtro-delito", "value"),
            Input("filtro-provincia", "value"),
            Input("filtro-comparar", "value"),
            Input("filtro-anio-inicio", "value"),
            Input("filtro-anio-fin", "value"),
        ],
    )
    def actualizar_evolucion(metrica, valor, categoria, delito, provincia,
                              comparar, anio_inicio, anio_fin):
        """Genera el gráfico de evolución temporal."""
        col = f"tasa_{metrica}" if valor == "tasa" else metrica
        df_f = filtrar_df(df, categoria, delito)
        df_f = filtrar_anios(df_f, anio_inicio, anio_fin)

        # Provincias a mostrar
        prov_principal = provincia if provincia else PROVINCIA_PRINCIPAL
        es_total_pais = (prov_principal == "Total País")
        if es_total_pais:
            provincias_plot = []
        else:
            provincias_plot = [prov_principal]
        if comparar:
            provincias_plot.extend([p for p in comparar if p != prov_principal and p != "Total País"])

        # Referencia nacional
        label_nac = "Total País" if valor == "tasa" else "Prom. Provincial"

        # Datos nacionales reales del Excel (sin fabricar tasas)
        agg_total = obtener_serie_nacional(df_nacional, df_f, metrica, valor,
                                             categoria, delito, anio_inicio, anio_fin)

        df_provs = df_f[df_f["provincia"].isin(provincias_plot)]
        agg_provs = df_provs.groupby(["anio", "provincia"])[col].sum().reset_index()

        etiq_valor = label_valor(metrica, valor)

        fig = go.Figure()

        # Referencia nacional como línea punteada
        fig.add_trace(go.Scatter(
            x=agg_total["anio"], y=agg_total[col],
            mode="lines+markers",
            name=label_nac,
            line=dict(color=COLORES["nacional"], dash="dash", width=2),
            marker=dict(size=6),
        ))

        # Provincias
        colores_prov = [COLORES["mendoza"], "#3498DB", "#2ECC71", "#9B59B6",
                        "#F39C12", "#1ABC9C", "#E67E22"]
        for i, prov in enumerate(provincias_plot):
            df_prov = agg_provs[agg_provs["provincia"] == prov]
            color = colores_prov[i % len(colores_prov)]
            width = 3 if prov == prov_principal else 1.5
            fig.add_trace(go.Scatter(
                x=df_prov["anio"], y=df_prov[col],
                mode="lines+markers",
                name=prov,
                line=dict(color=color, width=width),
                marker=dict(size=8 if prov == prov_principal else 5),
            ))

        fig.update_layout(
            xaxis_title="Año",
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

    @app.callback(
        Output("grafico-comparativa", "figure"),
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
    def actualizar_comparativa(metrica, valor, categoria, delito, provincia,
                                anio_inicio, anio_fin):
        """Genera el gráfico de barras horizontales comparativo."""
        col = f"tasa_{metrica}" if valor == "tasa" else metrica
        df_f = filtrar_df(df, categoria, delito)
        df_f = filtrar_periodo(df_f, anio_inicio, anio_fin)

        agg = agregar_por_provincia(df_f, col, valor)
        agg = agg.sort_values(col, ascending=True)

        prov_principal = provincia if provincia else PROVINCIA_PRINCIPAL

        # Colores: resaltar provincia principal
        colores = [
            COLORES["mendoza"] if p == prov_principal else COLORES["acento"]
            for p in agg["provincia"]
        ]

        es_rango = anio_inicio is not None and anio_fin is not None and anio_inicio != anio_fin
        etiq_valor = label_valor(metrica, valor, es_rango)

        fig = go.Figure(go.Bar(
            x=agg[col],
            y=agg["provincia"],
            orientation="h",
            marker_color=colores,
            text=agg[col].apply(lambda v: formato_ar(v, 1) if valor == "tasa" else formato_ar(v, 0)),
            textposition="outside",
            hovertemplate="%{y}: %{x:,.2f}<extra></extra>",
        ))

        # Línea de promedio nacional
        promedio = agg[col].mean()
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

    @app.callback(
        [
            Output("grafico-top-delitos", "figure"),
            Output("titulo-top-delitos", "children"),
        ],
        [
            Input("filtro-metrica", "value"),
            Input("filtro-valor", "value"),
            Input("filtro-categoria", "value"),
            Input("filtro-delito", "value"),
            Input("filtro-provincia", "value"),
            Input("filtro-anio-inicio", "value"),
            Input("filtro-anio-fin", "value"),
            Input("selector-top-delitos", "value"),
        ],
    )
    def actualizar_top_delitos(metrica, valor, categoria, delito, provincia,
                               anio_inicio, anio_fin, top_n):
        """Genera el gráfico de detalle por delito, respetando la categoría."""
        col = f"tasa_{metrica}" if valor == "tasa" else metrica
        prov = provincia if provincia else PROVINCIA_PRINCIPAL
        es_total_pais = (prov == "Total País")

        # Filtrar por categoría/delito (dedup padre/hijo incluido) y por ámbito.
        df_f = filtrar_df(df, categoria, delito)
        if not es_total_pais:
            df_f = df_f[df_f["provincia"] == prov]
        df_f = filtrar_periodo(df_f, anio_inicio, anio_fin)

        if metrica == "victimas":
            df_f = df_f.dropna(subset=[col])

        # Para tasas: promediar entre años; para cantidades: sumar
        if es_total_pais and df_nacional is not None and len(df_nacional) > 0:
            # Usar datos nacionales reales del Excel
            agg = obtener_delitos_nacional(df_nacional, col, valor, anio_inicio,
                                           anio_fin, categoria, delito)
        elif valor == "tasa":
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

        # Nombre con código SNIC
        def _nombre_con_codigo(delito):
            cod = codigos.get(delito, "")
            prefijo = f"{cod} - " if cod else ""
            nombre = delito if len(delito) <= 40 else delito[:40] + "..."
            return f"{prefijo}{nombre}"

        agg["delito_label"] = agg["delito"].apply(_nombre_con_codigo)

        es_rango = anio_inicio is not None and anio_fin is not None and anio_inicio != anio_fin
        etiq_valor = label_valor(metrica, valor, es_rango)

        fig = go.Figure(go.Bar(
            x=agg[col],
            y=agg["delito_label"],
            orientation="h",
            marker_color=COLORES["acento"],
            text=agg[col].apply(lambda v: formato_ar(v, 1) if valor == "tasa" else formato_ar(v, 0)),
            textposition="outside",
            hovertemplate="%{y}<br>" + f"{etiq_valor}: " + "%{x:,.2f}<extra></extra>",
        ))

        # Altura dinámica según cantidad de barras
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

        label_ambito = "Total País" if es_total_pais else prov
        cat_txt = f" — {categoria}" if categoria and categoria != "Todas" else ""
        titulo_completo = f"Detalle por delito{cat_txt} ({detalle}) — {label_ambito}"

        return fig, titulo_completo

    @app.callback(
        Output("grafico-genero", "figure"),
        [
            Input("filtro-categoria", "value"),
            Input("filtro-delito", "value"),
            Input("filtro-provincia", "value"),
            Input("filtro-anio-inicio", "value"),
            Input("filtro-anio-fin", "value"),
        ],
    )
    def actualizar_genero(categoria, delito, provincia, anio_inicio, anio_fin):
        """Genera el gráfico de dona de víctimas por género."""
        prov = provincia if provincia else PROVINCIA_PRINCIPAL

        df_f = filtrar_df(df, categoria, delito)
        df_f = filtrar_periodo(df_f, anio_inicio, anio_fin)
        if prov != "Total País":
            df_f = df_f[df_f["provincia"] == prov]
        df_prov = df_f[df_f["tiene_victimas"]]

        masc = df_prov["victimas_masc"].sum() if "victimas_masc" in df_prov.columns else 0
        fem = df_prov["victimas_fem"].sum() if "victimas_fem" in df_prov.columns else 0
        total_victimas = df_prov["victimas"].sum() if "victimas" in df_prov.columns else 0

        # Convertir NaN a 0 (manejar cualquier tipo)
        masc = 0 if (masc is None or pd.isna(masc)) else int(masc)
        fem = 0 if (fem is None or pd.isna(fem)) else int(fem)
        total_victimas = 0 if (total_victimas is None or pd.isna(total_victimas)) else int(total_victimas)

        # Calcular "sin dato" como la diferencia
        sd = max(0, total_victimas - masc - fem)

        # Si hay datos de género, mostrar dona; si no, mostrar mensaje
        if masc + fem > 0:
            labels = ["Masculino", "Femenino", "Sin dato"]
            values = [masc, fem, sd]
            colors = [COLORES["primario"], COLORES["arena"], "#BDC3C7"]
        else:
            labels = ["Sin datos de género"]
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

    @app.callback(
        Output("grafico-variacion", "figure"),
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
    def actualizar_variacion(metrica, valor, categoria, delito, provincia,
                              anio_inicio, anio_fin):
        """Genera el gráfico de variación interanual."""
        col = f"tasa_{metrica}" if valor == "tasa" else metrica
        prov = provincia if provincia else PROVINCIA_PRINCIPAL

        df_f = filtrar_df(df, categoria, delito)
        df_f = filtrar_anios(df_f, anio_inicio, anio_fin)

        if prov == "Total País":
            agg = obtener_serie_nacional(df_nacional, df_f, metrica, valor,
                                           categoria, delito, anio_inicio, anio_fin)
            agg = agg.sort_values("anio")
        else:
            df_prov = df_f[df_f["provincia"] == prov]
            agg = df_prov.groupby("anio")[col].sum().reset_index().sort_values("anio")

        # Calcular variación interanual
        agg["variacion"] = agg[col].pct_change() * 100

        # Eliminar primer año (sin variación)
        agg = agg.dropna(subset=["variacion"])

        colores = [
            COLORES["positivo"] if v < 0 else COLORES["negativo"]
            for v in agg["variacion"]
        ]

        etiq_valor = label_valor(metrica, valor)

        fig = go.Figure(go.Bar(
            x=agg["anio"],
            y=agg["variacion"],
            marker_color=colores,
            text=agg["variacion"].apply(lambda v: f"{formato_ar(v, 1, signo=True)}%"),
            textposition="outside",
            hovertemplate="Año %{x}<br>Variación: %{y:+.1f}%<extra></extra>",
        ))

        fig.add_hline(y=0, line_color="#333", line_width=1)

        fig.update_layout(
            xaxis_title="Año",
            yaxis_title="Variación (%)",
            margin=dict(l=50, r=20, t=30, b=50),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#E5E5E5", dtick=1, tickformat="d"),
            yaxis=dict(gridcolor="#E5E5E5"),
            separators=SEP_AR,
        )

        return fig

    @app.callback(
        [
            Output("grafico-radar", "figure"),
            Output("titulo-perfil-delictivo", "children"),
        ],
        [
            Input("filtro-provincia", "value"),
            Input("filtro-anio-inicio", "value"),
            Input("filtro-anio-fin", "value"),
        ],
    )
    def actualizar_radar(provincia, anio_inicio, anio_fin):
        """Genera el gráfico dumbbell de perfil delictivo."""
        prov = provincia if provincia else PROVINCIA_PRINCIPAL
        es_total_pais = (prov == "Total País")

        df_f = filtrar_periodo(df, anio_inicio, anio_fin)

        # Usar categorías como ejes del dumbbell
        categorias = list(CATEGORIAS_DELITOS.keys())

        # Valores por categoría: se acota por categoría y RECIÉN AHÍ se deduplica
        # padre/hijo, para que cada categoría agregue al nivel correcto sin doble
        # conteo (padre consolidado o suma de hijos según lo que exista).
        valores_prov = []
        valores_nac = []
        for cat in categorias:
            delitos_cat = CATEGORIAS_DELITOS[cat]
            df_cat = excluir_hijos_redundantes(
                excluir_padres_split(df_f[df_f["delito"].isin(delitos_cat)])
            )

            # Total País: usar datos nacionales reales si están disponibles
            if df_nacional is not None and len(df_nacional) > 0:
                df_nac_cat = excluir_hijos_redundantes(
                    excluir_padres_split(df_nacional[df_nacional["delito"].isin(delitos_cat)])
                )
                df_nac_cat = df_nac_cat[
                    (df_nac_cat["anio"] >= (anio_inicio if anio_inicio else df_f["anio"].min())) &
                    (df_nac_cat["anio"] <= (anio_fin if anio_fin else df_f["anio"].max()))
                ]
                if len(df_nac_cat) > 0 and "tasa_hechos" in df_nac_cat.columns:
                    por_anio = df_nac_cat.groupby("anio")["tasa_hechos"].sum()
                    val_nac = por_anio.dropna().mean() if len(por_anio.dropna()) > 0 else 0
                else:
                    val_nac = 0
            else:
                # Sin datos nacionales reales, no se fabrica tasa
                val_nac = 0
            valores_nac.append(val_nac)

            if es_total_pais:
                valores_prov.append(val_nac)
            else:
                prov_por_anio = df_cat[df_cat["provincia"] == prov].groupby("anio")["tasa_hechos"].sum()
                val_prov = prov_por_anio.mean() if len(prov_por_anio) > 0 else 0
                valores_prov.append(val_prov)

        # Ordenar categorías por valor de provincia (ascendente para barras horizontales)
        datos = sorted(zip(categorias, valores_prov, valores_nac),
                       key=lambda x: x[1], reverse=False)
        categorias_ord = [d[0] for d in datos]
        vals_prov = [d[1] for d in datos]
        vals_nac = [d[2] for d in datos]

        label_prov = "Total País" if es_total_pais else prov

        fig = go.Figure()

        # Barras Total País (azul, atrás)
        fig.add_trace(go.Bar(
            x=vals_nac,
            y=categorias_ord,
            orientation="h",
            marker_color=COLORES["nacional"],
            name="Total País",
            text=[formato_ar(v, 1) for v in vals_nac],
            textposition="outside",
            hovertemplate="%{y}<br>Total País: %{x:,.1f} c/100k<extra></extra>",
        ))

        # Barras provincia (roja, adelante)
        fig.add_trace(go.Bar(
            x=vals_prov,
            y=categorias_ord,
            orientation="h",
            marker_color=COLORES["mendoza"],
            name=label_prov,
            text=[formato_ar(v, 1) for v in vals_prov],
            textposition="outside",
            hovertemplate="%{y}<br>" + label_prov + ": %{x:,.1f} c/100k<extra></extra>",
        ))

        fig.update_layout(
            barmode="group",
            xaxis_title="Tasa promedio (c/100k hab.)",
            yaxis_title="",
            margin=dict(l=200, r=60, t=10, b=50),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#E5E5E5"),
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
            separators=SEP_AR,
        )

        titulo_perfil = f"Perfil Delictivo: {label_prov} vs Total País"
        return fig, titulo_perfil

    # --- Callback: click en mapa redirige al dashboard departamental ---
    @app.callback(
        Output("redirect-deptos", "data"),
        [Input("grafico-mapa", "clickData")],
        prevent_initial_call=True,
    )
    def click_mapa_redirige_deptos(click_data):
        """Al hacer click en una provincia del mapa, redirige al dashboard departamental."""
        if click_data and "points" in click_data:
            punto = click_data["points"][0]
            provincia = None
            if "location" in punto:
                provincia = punto["location"]
            elif "hovertext" in punto:
                provincia = punto["hovertext"]
            if provincia:
                return f"{DASHBOARD_DEPTOS_URL}/?provincia={provincia}"
        return no_update

