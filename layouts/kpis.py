"""Tarjetas KPI del dashboard."""

import dash_bootstrap_components as dbc
from dash import html


def crear_kpis():
    """Crea las 4 tarjetas KPI."""
    return dbc.Row(
        [
            dbc.Col(_tarjeta_kpi(
                id_valor="kpi-mendoza-valor",
                id_variacion="kpi-mendoza-variacion",
                id_semaforo="kpi-mendoza-semaforo",
                titulo="MENDOZA",
                id_titulo="kpi-mendoza-titulo",
            ), xs=12, sm=6, lg=3, className="mb-3"),

            dbc.Col(_tarjeta_kpi(
                id_valor="kpi-nacional-valor",
                id_variacion="kpi-nacional-variacion",
                id_semaforo="kpi-nacional-semaforo",
                titulo="TOTAL PAÍS",
                id_titulo="kpi-nacional-titulo",
            ), xs=12, sm=6, lg=3, className="mb-3"),

            dbc.Col(_tarjeta_kpi(
                id_valor="kpi-ranking-valor",
                id_variacion="kpi-ranking-variacion",
                id_semaforo="kpi-ranking-semaforo",
                titulo="RANKING MENDOZA",
                id_titulo="kpi-ranking-titulo",
            ), xs=12, sm=6, lg=3, className="mb-3"),

            dbc.Col(_tarjeta_kpi(
                id_valor="kpi-variacion-valor",
                id_variacion="kpi-variacion-detalle",
                id_semaforo="kpi-variacion-semaforo",
                titulo="VARIACIÓN INTERANUAL",
            ), xs=12, sm=6, lg=3, className="mb-3"),
        ],
        className="mb-3",
    )


def _tarjeta_kpi(id_valor, id_variacion, id_semaforo, titulo, id_titulo=None):
    """Crea una tarjeta KPI individual."""
    return dbc.Card(
        dbc.CardBody(
            [
                html.Div(
                    id=id_semaforo,
                    className="kpi-semaforo",
                ),
                html.H6(titulo, id=id_titulo, className="kpi-titulo") if id_titulo
                else html.H6(titulo, className="kpi-titulo"),
                html.H3(
                    "—",
                    id=id_valor,
                    className="kpi-valor",
                ),
                html.P(
                    "",
                    id=id_variacion,
                    className="kpi-variacion",
                ),
            ],
            className="text-center kpi-body",
        ),
        className="kpi-card h-100",
    )
