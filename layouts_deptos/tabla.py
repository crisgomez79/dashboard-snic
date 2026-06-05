"""Tabla de datos detallada con exportacion - Dashboard departamental."""

import dash_bootstrap_components as dbc
from dash import html, dcc, dash_table


def crear_tabla_deptos():
    """Crea la seccion de tabla con botones de exportacion."""
    return dbc.Row(
        dbc.Col(
            dbc.Card(
                dbc.CardBody([
                    html.H5("Tabla Detallada", className="grafico-titulo mb-3"),
                    dash_table.DataTable(
                        id="dep-tabla-datos",
                        columns=[],
                        data=[],
                        page_size=20,
                        sort_action="native",
                        filter_action="native",
                        style_table={"overflowX": "auto"},
                        style_header={
                            "backgroundColor": "#1B3A5C",
                            "color": "white",
                            "fontWeight": "bold",
                            "textAlign": "center",
                            "padding": "10px",
                        },
                        style_cell={
                            "textAlign": "center",
                            "padding": "8px",
                            "fontSize": "13px",
                            "fontFamily": "'Segoe UI', sans-serif",
                        },
                        style_data_conditional=[
                            {
                                "if": {"row_index": "odd"},
                                "backgroundColor": "#F8F9FA",
                            },
                            {
                                "if": {"state": "active"},
                                "backgroundColor": "#D6EAF8",
                                "border": "1px solid #3498DB",
                            },
                        ],
                        style_as_list_view=True,
                    ),
                    html.Small(
                        '"-" indica que el delito no registra datos de victimas.',
                        className="text-muted mt-2 d-block",
                    ),
                ]),
                className="grafico-card",
            ),
            xs=12,
            className="mb-3",
        ),
    )
