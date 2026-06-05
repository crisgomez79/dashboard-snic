"""Callbacks de filtros: cascading categoría → delito."""

from dash import callback, Input, Output
from config import CATEGORIAS_DELITOS, DELITOS_CON_VICTIMAS


def registrar_callbacks_filtros(app, df, codigos_delitos=None):
    """Registra los callbacks de filtros."""
    codigos = codigos_delitos or {}

    @app.callback(
        [Output("filtro-delito", "options"),
         Output("filtro-delito", "value")],
        [Input("filtro-categoria", "value")],
    )
    def actualizar_dropdown_delitos(categoria):
        """Filtra el dropdown de delitos según la categoría seleccionada."""
        if not categoria or categoria == "Todas":
            delitos = sorted(df["delito"].unique().tolist())
        else:
            delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
            delitos = [d for d in delitos_cat if d in df["delito"].unique()]

        opciones = [{"label": "Todos", "value": "Todos"}]
        for d in delitos:
            cod = codigos.get(d, "")
            prefijo = f"{cod} - " if cod else ""
            if d in DELITOS_CON_VICTIMAS:
                label = f"{prefijo}{d}"
            else:
                label = f"{prefijo}{d} (sin víctimas)"
            opciones.append({"label": label, "value": d})

        return opciones, "Todos"
