"""Contenedores de gráficos del dashboard."""

import dash_bootstrap_components as dbc
from dash import html, dcc

def crear_graficos():
    """Crea todos los contenedores de gráficos."""
    return html.Div([
        # Fila 1: Mapa + Evolución temporal
        _fila_mapa_evolucion(),
        # Fila 2: Comparativa provincial (ancho completo)
        _fila_comparativa(),
        # Fila 3: Top delitos + Género
        _fila_top_genero(),
        # Fila 4: Variación interanual + Radar
        _fila_variacion_radar(),
    ])


def _fila_mapa_evolucion():
    """Fila 1: Mapa coroplético + Evolución temporal."""
    return dbc.Row(
        [
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Mapa por Provincia", className="grafico-titulo"),
                        html.Div(id="aviso-mapa"),
                        dcc.Graph(
                            id="grafico-mapa",
                            config={"displayModeBar": True, "toImageButtonOptions": {
                                "format": "png", "width": 800, "height": 600,
                            }},
                            style={"height": "500px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=6,
                className="mb-3",
            ),
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Evolución Temporal", className="grafico-titulo"),
                        dcc.Graph(
                            id="grafico-evolucion",
                            config={"displayModeBar": True, "toImageButtonOptions": {
                                "format": "png", "width": 800, "height": 600,
                            }},
                            style={"height": "500px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=6,
                className="mb-3",
            ),
        ],
    )


def _fila_comparativa():
    """Fila 2: Comparativa provincial (ancho completo)."""
    return dbc.Row(
        dbc.Col(
            dbc.Card(
                dbc.CardBody([
                    html.H5("Comparativa Provincial", className="grafico-titulo"),
                    dcc.Graph(
                        id="grafico-comparativa",
                        config={"displayModeBar": True, "toImageButtonOptions": {
                            "format": "png", "width": 1200, "height": 600,
                        }},
                        style={"height": "600px"},
                    ),
                ]),
                className="grafico-card",
            ),
            xs=12,
            className="mb-3",
        ),
    )


def _fila_top_genero():
    """Fila 3: Top 10 delitos + Víctimas por género."""
    return dbc.Row(
        [
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col(
                                html.H5(id="titulo-top-delitos", className="grafico-titulo"),
                                width="auto",
                            ),
                            dbc.Col(
                                dbc.RadioItems(
                                    id="selector-top-delitos",
                                    options=[
                                        {"label": "Top 10", "value": 10},
                                        {"label": "Todos", "value": 0},
                                    ],
                                    value=10,
                                    inline=True,
                                    className="filtro-radio ms-3",
                                ),
                                width="auto",
                                className="d-flex align-items-center",
                            ),
                        ], align="center", className="mb-2"),
                        dcc.Graph(
                            id="grafico-top-delitos",
                            config={"displayModeBar": True},
                            style={"height": "450px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=7,
                className="mb-3",
            ),
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Víctimas por Género", className="grafico-titulo"),
                        dcc.Graph(
                            id="grafico-genero",
                            config={"displayModeBar": True},
                            style={"height": "450px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=5,
                className="mb-3",
            ),
        ],
    )


def _fila_variacion_radar():
    """Fila 4: Variación interanual + Perfil delictivo radar."""
    return dbc.Row(
        [
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Variación Interanual", className="grafico-titulo"),
                        dcc.Graph(
                            id="grafico-variacion",
                            config={"displayModeBar": True},
                            style={"height": "450px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=6,
                className="mb-3",
            ),
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Perfil Delictivo: Provincia vs Total País",
                                id="titulo-perfil-delictivo",
                                className="grafico-titulo"),
                        dcc.Graph(
                            id="grafico-radar",
                            config={"displayModeBar": True},
                            style={"height": "450px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=6,
                className="mb-3",
            ),
        ],
    )
