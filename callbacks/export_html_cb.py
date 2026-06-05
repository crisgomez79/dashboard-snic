"""Callback de exportación a HTML estático."""

import io
import plotly
from dash import Input, Output, State, dcc, no_update
from config import PROVINCIA_PRINCIPAL, formato_ar


def registrar_callback_export_html(app):
    """Registra el callback de exportación HTML."""

    @app.callback(
        Output("download-html", "data"),
        Input("btn-export-html", "n_clicks"),
        [
            State("grafico-mapa", "figure"),
            State("grafico-evolucion", "figure"),
            State("grafico-comparativa", "figure"),
            State("grafico-top-delitos", "figure"),
            State("grafico-genero", "figure"),
            State("grafico-variacion", "figure"),
            State("grafico-radar", "figure"),
            State("tabla-datos", "data"),
            State("tabla-datos", "columns"),
            # KPIs
            State("kpi-mendoza-titulo", "children"),
            State("kpi-mendoza-valor", "children"),
            State("kpi-mendoza-variacion", "children"),
            State("kpi-mendoza-semaforo", "className"),
            State("kpi-nacional-titulo", "children"),
            State("kpi-nacional-valor", "children"),
            State("kpi-nacional-variacion", "children"),
            State("kpi-ranking-titulo", "children"),
            State("kpi-ranking-valor", "children"),
            State("kpi-ranking-variacion", "children"),
            State("kpi-ranking-semaforo", "className"),
            State("kpi-variacion-valor", "children"),
            State("kpi-variacion-detalle", "children"),
            State("kpi-variacion-semaforo", "className"),
            # Filtros actuales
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
    def exportar_html(n_clicks,
                      fig_mapa, fig_evolucion, fig_comparativa,
                      fig_top, fig_genero, fig_variacion, fig_radar,
                      tabla_data, tabla_columns,
                      titulo_prov, valor_prov, var_prov, sem_prov,
                      titulo_nac, valor_nac, var_nac,
                      titulo_rank, valor_rank, var_rank, sem_rank,
                      valor_variacion, detalle_variacion, sem_variacion,
                      metrica, valor, categoria, delito, provincia,
                      anio_inicio, anio_fin):
        """Genera un archivo HTML con todos los gráficos y KPIs."""
        if not n_clicks:
            return no_update

        prov = provincia or PROVINCIA_PRINCIPAL
        anio_txt = f"{anio_inicio}-{anio_fin}" if anio_inicio != anio_fin else str(anio_fin)

        # Convertir figuras a HTML embebido
        graficos = {
            "Mapa por Provincia": fig_mapa,
            "Evolución Temporal": fig_evolucion,
            "Comparativa Provincial": fig_comparativa,
            "Top Delitos": fig_top,
            "Víctimas por Género": fig_genero,
            "Variación Interanual": fig_variacion,
            f"Perfil Delictivo: {prov} vs Promedio Nacional": fig_radar,
        }

        graficos_html = ""
        for titulo, fig_dict in graficos.items():
            if fig_dict:
                fig = plotly.graph_objects.Figure(fig_dict)
                fig.update_layout(
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                )
                div_html = plotly.io.to_html(
                    fig, full_html=False, include_plotlyjs=False,
                    config={"displayModeBar": False},
                )
                graficos_html += f"""
                <div class="grafico-seccion">
                    <h3>{titulo}</h3>
                    {div_html}
                </div>
                """

        # Tabla HTML
        tabla_html = _generar_tabla_html(tabla_data, tabla_columns)

        # Color del semáforo
        def color_sem(clase):
            if not clase:
                return "#999"
            if "verde" in clase:
                return "#27AE60"
            if "rojo" in clase:
                return "#E74C3C"
            if "amarillo" in clase:
                return "#F39C12"
            return "#999"

        # Filtros aplicados
        filtros_txt = (
            f"Métrica: {metrica.capitalize()} | "
            f"Valor: {'Tasa (c/100k)' if valor == 'tasa' else 'Cantidad'} | "
            f"Categoría: {categoria or 'Todas'} | "
            f"Delito: {delito or 'Todos'} | "
            f"Provincia: {prov} | "
            f"Período: {anio_txt}"
        )

        html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte SNIC - {prov} - {anio_txt}</title>
    <script src="https://cdn.plot.ly/plotly-3.0.1.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #F0F2F5;
            color: #2C3E50;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #000F9F, #0A2DB8);
            color: white;
            padding: 25px 30px;
            border-radius: 8px;
            margin-bottom: 20px;
        }}
        .header h1 {{ font-size: 1.6rem; margin-bottom: 5px; }}
        .header p {{ opacity: 0.85; font-size: 0.9rem; }}
        .filtros {{
            background: white;
            padding: 12px 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 0.85rem;
            color: #555;
            border-left: 4px solid #3CB4E5;
        }}
        .kpis {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 15px;
            margin-bottom: 25px;
        }}
        .kpi-card {{
            background: white;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.08);
            border-top: 4px solid;
        }}
        .kpi-card h4 {{ font-size: 0.75rem; text-transform: uppercase; color: #666; letter-spacing: 1px; }}
        .kpi-card .valor {{ font-size: 1.8rem; font-weight: 700; margin: 8px 0; }}
        .kpi-card .detalle {{ font-size: 0.8rem; color: #888; }}
        .grafico-seccion {{
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.08);
        }}
        .grafico-seccion h3 {{
            font-size: 1rem;
            color: #000F9F;
            border-bottom: 2px solid #E8E8E8;
            padding-bottom: 8px;
            margin-bottom: 15px;
        }}
        .fila-graficos {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.85rem;
        }}
        th {{
            background: #000F9F;
            color: white;
            padding: 10px 8px;
            text-align: center;
            font-weight: 600;
        }}
        td {{
            padding: 8px;
            text-align: center;
            border-bottom: 1px solid #E8E8E8;
        }}
        tr:nth-child(even) {{ background: #F8F9FA; }}
        .footer {{
            text-align: center;
            color: #999;
            font-size: 0.8rem;
            margin-top: 30px;
            padding-top: 15px;
            border-top: 1px solid #ddd;
        }}
        @media (max-width: 768px) {{
            .fila-graficos {{ grid-template-columns: 1fr; }}
            .kpis {{ grid-template-columns: 1fr 1fr; }}
        }}
        @media print {{
            body {{ padding: 10px; }}
            .grafico-seccion {{ page-break-inside: avoid; }}
        }}
    </style>
</head>
<body>

<div class="header">
    <h1>Dashboard SNIC - Reporte</h1>
    <p>Observatorio Provincial de Seguridad Ciudadana - Ministerio de Seguridad y Justicia</p>
</div>

<div class="filtros">
    {filtros_txt}
</div>

<div class="kpis">
    <div class="kpi-card" style="border-color: {color_sem(sem_prov)}">
        <h4>{titulo_prov or prov.upper()}</h4>
        <div class="valor">{valor_prov or '—'}</div>
        <div class="detalle">{var_prov or ''}</div>
    </div>
    <div class="kpi-card" style="border-color: #999">
        <h4>{titulo_nac or 'TOTAL PAÍS'}</h4>
        <div class="valor">{valor_nac or '—'}</div>
        <div class="detalle">{var_nac or ''}</div>
    </div>
    <div class="kpi-card" style="border-color: {color_sem(sem_rank)}">
        <h4>{titulo_rank or 'RANKING'}</h4>
        <div class="valor">{valor_rank or '—'}</div>
        <div class="detalle">{var_rank or ''}</div>
    </div>
    <div class="kpi-card" style="border-color: {color_sem(sem_variacion)}">
        <h4>VARIACIÓN INTERANUAL</h4>
        <div class="valor">{valor_variacion or '—'}</div>
        <div class="detalle">{detalle_variacion or ''}</div>
    </div>
</div>

{graficos_html}

<div class="grafico-seccion">
    <h3>Tabla Detallada</h3>
    {tabla_html}
</div>

<div class="footer">
    Dashboard SNIC - Observatorio Provincial de Seguridad Ciudadana |
    Ministerio de Seguridad y Justicia - Provincia de {PROVINCIA_PRINCIPAL}<br>
    Reporte generado con los filtros seleccionados
</div>

</body>
</html>"""

        nombre = f"Reporte_SNIC_{prov}_{anio_txt}.html"
        return dcc.send_string(html_content, nombre)


def _generar_tabla_html(data, columns):
    """Genera una tabla HTML a partir de los datos del DataTable."""
    if not data or not columns:
        return "<p>Sin datos</p>"

    cols = [c["name"] for c in columns]
    filas_html = ""
    for row in data:
        celdas = "".join(f"<td>{row.get(c['id'], '—')}</td>" for c in columns)
        filas_html += f"<tr>{celdas}</tr>\n"

    return f"""
    <table>
        <thead>
            <tr>{''.join(f'<th>{c}</th>' for c in cols)}</tr>
        </thead>
        <tbody>
            {filas_html}
        </tbody>
    </table>
    """
