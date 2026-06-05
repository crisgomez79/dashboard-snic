"""Callback de exportacion a HTML estatico - Dashboard departamental."""

import io
import plotly
from dash import Input, Output, State, dcc
from config_deptos import DEFAULTS, formato_ar


def registrar_callback_export_html_deptos(app):
    """Registra el callback de exportacion HTML departamental."""

    @app.callback(
        Output("dep-download-html", "data"),
        Input("dep-btn-export-html", "n_clicks"),
        [
            State("dep-grafico-mapa", "figure"),
            State("dep-grafico-evolucion", "figure"),
            State("dep-grafico-comparativa", "figure"),
            State("dep-grafico-top-delitos", "figure"),
            State("dep-grafico-genero", "figure"),
            State("dep-grafico-variacion", "figure"),
            State("dep-grafico-perfil", "figure"),
            State("dep-tabla-datos", "data"),
            State("dep-tabla-datos", "columns"),
            # KPIs
            State("dep-kpi-depto-titulo", "children"),
            State("dep-kpi-depto-valor", "children"),
            State("dep-kpi-depto-variacion", "children"),
            State("dep-kpi-depto-semaforo", "className"),
            State("dep-kpi-provincia-titulo", "children"),
            State("dep-kpi-provincia-valor", "children"),
            State("dep-kpi-provincia-variacion", "children"),
            State("dep-kpi-ranking-titulo", "children"),
            State("dep-kpi-ranking-valor", "children"),
            State("dep-kpi-ranking-variacion", "children"),
            State("dep-kpi-ranking-semaforo", "className"),
            State("dep-kpi-variacion-valor", "children"),
            State("dep-kpi-variacion-detalle", "children"),
            State("dep-kpi-variacion-semaforo", "className"),
            # Filtros actuales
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
    def exportar_html(n_clicks,
                      fig_mapa, fig_evolucion, fig_comparativa,
                      fig_top, fig_genero, fig_variacion, fig_perfil,
                      tabla_data, tabla_columns,
                      titulo_depto, valor_depto, var_depto, sem_depto,
                      titulo_prov, valor_prov, var_prov,
                      titulo_rank, valor_rank, var_rank, sem_rank,
                      valor_variacion, detalle_variacion, sem_variacion,
                      metrica, valor, categoria, delito, provincia,
                      departamento, anio_inicio, anio_fin):
        """Genera un archivo HTML con todos los graficos y KPIs."""
        if not n_clicks:
            from dash import no_update
            return no_update

        provincia = provincia or DEFAULTS["provincia"]
        departamento = departamento or DEFAULTS["departamento"]
        anio_txt = (
            f"{anio_inicio}-{anio_fin}"
            if anio_inicio != anio_fin
            else str(anio_fin)
        )

        label_depto = "Todos los deptos." if departamento == "Todos" else departamento

        # Convertir figuras a HTML embebido
        graficos = {
            "Mapa por Departamento": fig_mapa,
            "Evolucion Temporal": fig_evolucion,
            "Comparativa Departamental": fig_comparativa,
            "Top Delitos": fig_top,
            "Victimas por Genero": fig_genero,
            "Variacion Interanual": fig_variacion,
            f"Perfil Delictivo: {label_depto} vs Prov. {provincia}": fig_perfil,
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

        # Color del semaforo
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
            f"Metrica: {metrica.capitalize()} | "
            f"Valor: {'Tasa (c/100k)' if valor == 'tasa' else 'Cantidad'} | "
            f"Categoria: {categoria or 'Todas'} | "
            f"Delito: {delito or 'Todos'} | "
            f"Provincia: {provincia} | "
            f"Departamento: {label_depto} | "
            f"Periodo: {anio_txt}"
        )

        html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte SNIC Departamental - {provincia} - {label_depto} - {anio_txt}</title>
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
    <h1>Dashboard SNIC Departamental - Reporte</h1>
    <p>{provincia} — {label_depto} | Observatorio Provincial de Seguridad Ciudadana</p>
</div>

<div class="filtros">
    {filtros_txt}
</div>

<div class="kpis">
    <div class="kpi-card" style="border-color: {color_sem(sem_depto)}">
        <h4>{titulo_depto or label_depto.upper()}</h4>
        <div class="valor">{valor_depto or '—'}</div>
        <div class="detalle">{var_depto or ''}</div>
    </div>
    <div class="kpi-card" style="border-color: #999">
        <h4>{titulo_prov or provincia.upper()}</h4>
        <div class="valor">{valor_prov or '—'}</div>
        <div class="detalle">{var_prov or ''}</div>
    </div>
    <div class="kpi-card" style="border-color: {color_sem(sem_rank)}">
        <h4>{titulo_rank or 'RANKING'}</h4>
        <div class="valor">{valor_rank or '—'}</div>
        <div class="detalle">{var_rank or ''}</div>
    </div>
    <div class="kpi-card" style="border-color: {color_sem(sem_variacion)}">
        <h4>VARIACION INTERANUAL</h4>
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
    Dashboard SNIC Departamental - Observatorio Provincial de Seguridad Ciudadana |
    Ministerio de Seguridad y Justicia - {provincia}<br>
    Reporte generado con los filtros seleccionados
</div>

</body>
</html>"""

        nombre = f"Reporte_SNIC_{provincia}_{label_depto}_{anio_txt}.html"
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
