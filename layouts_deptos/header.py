"""Header institucional del dashboard departamental."""

import dash_bootstrap_components as dbc
from dash import html, dcc


def crear_header_deptos(fecha_actualizacion=""):
    """Crea el header institucional del dashboard departamental."""
    return html.Div([
        # Header principal
        dbc.Navbar(
            dbc.Container(
                [
                    dbc.Row(
                        [
                            dbc.Col(
                                html.Div(
                                    [
                                        html.H1(
                                            "Dashboard SNIC - Departamentos",
                                            className="header-titulo mb-0",
                                        ),
                                        html.P(
                                            "Analisis Departamental - Observatorio Provincial de Seguridad Ciudadana",
                                            className="header-subtitulo mb-0",
                                        ),
                                    ],
                                ),
                                width="auto",
                            ),
                            dbc.Col(
                                html.Div(
                                    [
                                        html.Div(
                                            [
                                                html.A(
                                                    dbc.Button(
                                                        "Volver a Argentina",
                                                        color="warning",
                                                        size="sm",
                                                    ),
                                                    href="http://localhost:8050",
                                                    className="me-2",
                                                ),
                                                dbc.Button(
                                                    "Exportar HTML",
                                                    id="dep-btn-export-html",
                                                    color="light",
                                                    size="sm",
                                                    className="me-2",
                                                ),
                                                dcc.Download(id="dep-download-html"),
                                                dbc.Button(
                                                    "Exportar Excel",
                                                    id="dep-btn-export-excel",
                                                    color="light",
                                                    size="sm",
                                                ),
                                                dcc.Download(id="dep-download-excel"),
                                            ],
                                            className="mb-1",
                                        ),
                                        html.Div(
                                            [
                                                html.Span(
                                                    "Analisis Departamental | Departamentos vs Provincia",
                                                    className="header-descripcion",
                                                ),
                                                html.Span(" | ", className="header-fecha"),
                                                html.Small(
                                                    f"Ultima actualizacion: {fecha_actualizacion}",
                                                    id="dep-fecha-actualizacion",
                                                    className="header-fecha",
                                                ),
                                            ],
                                        ),
                                    ],
                                    className="text-end",
                                ),
                                width="auto",
                                className="ms-auto",
                            ),
                        ],
                        align="center",
                        className="w-100",
                    ),
                ],
                fluid=True,
            ),
            color="primary",
            dark=True,
            className="mb-3 header-navbar",
        ),
    ])
