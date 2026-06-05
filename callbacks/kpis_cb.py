"""Callbacks de KPIs: cálculo de indicadores, ranking, semáforo."""

import numpy as np
import pandas as pd
from dash import callback, Input, Output
from config import (
    COLORES, PROVINCIA_PRINCIPAL, TOTAL_PROVINCIAS, CATEGORIAS_DELITOS,
    formato_ar,
)
from callbacks.utils import (
    filtrar_df, excluir_hijos_redundantes, excluir_padres_split, agregar_por_provincia,
)


def registrar_callbacks_kpis(app, df, df_nacional=None):
    """Registra los callbacks de KPIs."""

    @app.callback(
        [
            Output("kpi-mendoza-valor", "children"),
            Output("kpi-mendoza-variacion", "children"),
            Output("kpi-mendoza-semaforo", "className"),
            Output("kpi-nacional-valor", "children"),
            Output("kpi-nacional-variacion", "children"),
            Output("kpi-nacional-semaforo", "className"),
            Output("kpi-ranking-valor", "children"),
            Output("kpi-ranking-variacion", "children"),
            Output("kpi-ranking-semaforo", "className"),
            Output("kpi-variacion-valor", "children"),
            Output("kpi-variacion-detalle", "children"),
            Output("kpi-variacion-semaforo", "className"),
            Output("kpi-mendoza-titulo", "children"),
            Output("kpi-nacional-titulo", "children"),
            Output("kpi-ranking-titulo", "children"),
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
    def actualizar_kpis(metrica, valor, categoria, delito, provincia, anio_inicio, anio_fin):
        """Calcula y actualiza los 4 KPIs."""
        # Determinar columna de datos
        if valor == "tasa":
            col = f"tasa_{metrica}"
        else:
            col = metrica

        # Filtrar por delito/categoría
        df_filtrado = filtrar_df(df, categoria, delito)

        anio_fin = anio_fin if anio_fin else df["anio"].max()
        anio_inicio = anio_inicio if anio_inicio else anio_fin

        # Primer año disponible en los datos
        anio_min_datos = df["anio"].min()

        # Filtrar por rango de años
        df_periodo = df_filtrado[(df_filtrado["anio"] >= anio_inicio) & (df_filtrado["anio"] <= anio_fin)]

        # Período anterior (mismo rango de duración, inmediatamente antes)
        duracion = anio_fin - anio_inicio + 1
        hay_periodo_anterior = (anio_inicio - duracion) >= anio_min_datos
        df_periodo_ant = df_filtrado[(df_filtrado["anio"] >= anio_inicio - duracion) & (df_filtrado["anio"] < anio_inicio)]

        # Si la métrica es victimas y la columna tiene NaN, manejar
        if metrica == "victimas":
            df_periodo = df_periodo.dropna(subset=[col]) if col in df_periodo.columns else df_periodo
            df_periodo_ant = df_periodo_ant.dropna(subset=[col]) if col in df_periodo_ant.columns else df_periodo_ant

        # Agregar por provincia
        agg = agregar_por_provincia(df_periodo, col, valor)
        agg_ant = agregar_por_provincia(df_periodo_ant, col, valor)

        # --- KPI 1: Provincia seleccionada o Total País ---
        prov = provincia if provincia else PROVINCIA_PRINCIPAL
        es_total_pais = (prov == "Total País")

        if es_total_pais:
            # Total País: usar datos nacionales reales del Excel
            if valor == "tasa":
                val_mendoza = _obtener_valor_nacional(df_nacional, df_periodo, metrica, "tasa", categoria, delito, anio_inicio, anio_fin)
                val_mendoza_ant = _obtener_valor_nacional(df_nacional, df_periodo_ant, metrica, "tasa", categoria, delito, anio_inicio - duracion, anio_inicio - 1)
            else:
                val_mendoza = _obtener_valor_nacional(df_nacional, df_periodo, metrica, "cantidad", categoria, delito, anio_inicio, anio_fin)
                val_mendoza_ant = _obtener_valor_nacional(df_nacional, df_periodo_ant, metrica, "cantidad", categoria, delito, anio_inicio - duracion, anio_inicio - 1)
        else:
            val_mendoza = agg.loc[agg["provincia"] == prov, col]
            val_mendoza = val_mendoza.values[0] if len(val_mendoza) > 0 else 0

            val_mendoza_ant = agg_ant.loc[agg_ant["provincia"] == prov, col]
            val_mendoza_ant = val_mendoza_ant.values[0] if len(val_mendoza_ant) > 0 else 0

        if val_mendoza_ant > 0 and hay_periodo_anterior:
            var_mendoza = ((val_mendoza - val_mendoza_ant) / val_mendoza_ant) * 100
        else:
            var_mendoza = None

        es_rango = anio_inicio != anio_fin
        prefijo_tasa = "Tasa prom. " if es_rango and valor == "tasa" else ""
        mendoza_texto = _formatear_valor(val_mendoza, valor, es_rango)
        if not es_rango:
            mendoza_var_texto = f"{formato_ar(var_mendoza, 1, signo=True)}% vs {anio_fin - 1}" if var_mendoza is not None else ""
        elif hay_periodo_anterior and var_mendoza is not None:
            mendoza_var_texto = f"{prefijo_tasa}{formato_ar(var_mendoza, 1, signo=True)}% vs período anterior"
        else:
            mendoza_var_texto = "Sin datos para comparar"

        # --- KPI 2: Total País (datos reales del Excel nacional) ---
        val_nacional = _obtener_valor_nacional(df_nacional, df_periodo, metrica, valor, categoria, delito, anio_inicio, anio_fin)
        val_nacional_ant = _obtener_valor_nacional(df_nacional, df_periodo_ant, metrica, valor, categoria, delito, anio_inicio - duracion, anio_inicio - 1)

        if val_nacional_ant > 0 and hay_periodo_anterior:
            var_nacional = ((val_nacional - val_nacional_ant) / val_nacional_ant) * 100
        else:
            var_nacional = None

        nacional_texto = _formatear_valor(val_nacional, valor, es_rango)
        if not es_rango:
            nacional_var_texto = f"{formato_ar(var_nacional, 1, signo=True)}% vs {anio_fin - 1}" if var_nacional is not None else ""
        elif hay_periodo_anterior and var_nacional is not None:
            nacional_var_texto = f"{prefijo_tasa}{formato_ar(var_nacional, 1, signo=True)}% vs período anterior"
        else:
            nacional_var_texto = "Sin datos para comparar"

        # --- KPI 3: Ranking ---
        if es_total_pais:
            ranking = "—"
            total_prov = TOTAL_PROVINCIAS
        elif len(agg) > 0:
            agg_sorted = agg.sort_values(col, ascending=False).reset_index(drop=True)
            ranking_idx = agg_sorted.index[agg_sorted["provincia"] == prov]
            if len(ranking_idx) > 0:
                ranking = ranking_idx[0] + 1
            else:
                ranking = "—"
            total_prov = len(agg_sorted)
        else:
            ranking = "—"
            total_prov = TOTAL_PROVINCIAS

        ranking_texto = f"{ranking}°" if isinstance(ranking, int) else "—"
        ranking_var_texto = f"de {total_prov} provincias"

        # --- KPI 4: Variación interanual (siempre último año vs año anterior) ---
        label_prov = "Total País" if es_total_pais else prov

        # Calcular variación del último año vs el año anterior
        df_ultimo = df_filtrado[df_filtrado["anio"] == anio_fin]
        df_anio_prev = df_filtrado[df_filtrado["anio"] == anio_fin - 1]

        if metrica == "victimas":
            df_ultimo = df_ultimo.dropna(subset=[col]) if col in df_ultimo.columns else df_ultimo
            df_anio_prev = df_anio_prev.dropna(subset=[col]) if col in df_anio_prev.columns else df_anio_prev

        if es_total_pais:
            val_ult = _obtener_valor_nacional(df_nacional, df_ultimo, metrica, valor, categoria, delito, anio_fin, anio_fin)
            val_prev = _obtener_valor_nacional(df_nacional, df_anio_prev, metrica, valor, categoria, delito, anio_fin - 1, anio_fin - 1)
        else:
            agg_ult = agregar_por_provincia(df_ultimo, col, valor)
            agg_prev = agregar_por_provincia(df_anio_prev, col, valor)
            val_ult = agg_ult.loc[agg_ult["provincia"] == prov, col]
            val_ult = val_ult.values[0] if len(val_ult) > 0 else 0
            val_prev = agg_prev.loc[agg_prev["provincia"] == prov, col]
            val_prev = val_prev.values[0] if len(val_prev) > 0 else 0

        if val_prev > 0 and (anio_fin - 1) >= anio_min_datos:
            var_interanual = ((val_ult - val_prev) / val_prev) * 100
            variacion_texto = f"{formato_ar(var_interanual, 1, signo=True)}%"
        else:
            var_interanual = None
            variacion_texto = "—"

        variacion_detalle = f"{label_prov} {anio_fin} vs {anio_fin - 1}"

        # --- Semáforos ---
        # Siempre comparar por tasas (comparación justa independiente de población)
        if es_total_pais:
            ratio = 1.0
        elif valor == "tasa":
            ratio = val_mendoza / val_nacional if val_nacional > 0 else 1.0
        else:
            # En modo cantidad, obtener tasas reales para el semáforo
            tasa_nac = _obtener_valor_nacional(df_nacional, df_periodo, metrica, "tasa", categoria, delito, anio_inicio, anio_fin)
            if tasa_nac > 0:
                agg_tasas = agregar_por_provincia(df_periodo, f"tasa_{metrica}", "tasa")
                val_t = agg_tasas.loc[agg_tasas["provincia"] == prov, f"tasa_{metrica}"]
                tasa_prov = val_t.values[0] if len(val_t) > 0 else 0
                ratio = tasa_prov / tasa_nac
            else:
                ratio = 1.0

        if ratio < 0.9:
            sem_mendoza = "kpi-semaforo semaforo-verde"
        elif ratio <= 1.1:
            sem_mendoza = "kpi-semaforo semaforo-amarillo"
        else:
            sem_mendoza = "kpi-semaforo semaforo-rojo"

        # Semáforo ranking
        if isinstance(ranking, int):
            if ranking <= 8:
                sem_ranking = "kpi-semaforo semaforo-rojo"
            elif ranking <= 16:
                sem_ranking = "kpi-semaforo semaforo-amarillo"
            else:
                sem_ranking = "kpi-semaforo semaforo-verde"
        else:
            sem_ranking = "kpi-semaforo"

        # Semáforo variación (usa la variación interanual del KPI 4)
        if var_interanual is None:
            sem_variacion = "kpi-semaforo"
        elif var_interanual < -2:
            sem_variacion = "kpi-semaforo semaforo-verde"
        elif var_interanual <= 2:
            sem_variacion = "kpi-semaforo semaforo-amarillo"
        else:
            sem_variacion = "kpi-semaforo semaforo-rojo"

        sem_nacional = "kpi-semaforo"  # neutro

        # Títulos dinámicos
        titulo_prov = "TOTAL PAÍS" if es_total_pais else prov.upper()
        titulo_nacional = "TOTAL PAÍS"
        titulo_ranking = "RANKING" if es_total_pais else f"RANKING {prov.upper()}"

        return (
            mendoza_texto, mendoza_var_texto, sem_mendoza,
            nacional_texto, nacional_var_texto, sem_nacional,
            ranking_texto, ranking_var_texto, sem_ranking,
            variacion_texto, variacion_detalle, sem_variacion,
            titulo_prov, titulo_nacional, titulo_ranking,
        )


def _obtener_valor_nacional(df_nacional, df_periodo_fallback, metrica, valor,
                            categoria, delito, anio_inicio, anio_fin):
    """Obtiene el valor nacional desde el Excel real. Si no hay dato, retorna 0."""
    if df_nacional is None or len(df_nacional) == 0:
        return 0

    col = f"tasa_{metrica}" if valor == "tasa" else metrica

    df_nac = df_nacional[(df_nacional["anio"] >= anio_inicio) & (df_nacional["anio"] <= anio_fin)]

    if len(df_nac) == 0:
        return 0

    # Acotar primero (delito o categoría) y deduplicar padre/hijo después.
    if delito and delito != "Todos":
        delito_limpio = delito.replace(" (sin víctimas)", "")
        df_sel = excluir_hijos_redundantes(df_nac[df_nac["delito"] == delito_limpio])
    else:
        df_sel = df_nac
        if categoria and categoria != "Todas":
            delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
            df_sel = excluir_padres_split(df_sel[df_sel["delito"].isin(delitos_cat)])
        df_sel = excluir_hijos_redundantes(df_sel)

    if len(df_sel) == 0 or col not in df_sel.columns:
        return 0

    if valor == "tasa":
        por_anio = df_sel.groupby("anio")[col].sum()
        vals = por_anio.dropna()
        return vals.mean() if len(vals) > 0 else 0
    else:
        vals = df_sel[col].dropna()
        return vals.sum() if len(vals) > 0 else 0


def _formatear_valor(valor, tipo_valor, es_rango=False):
    """Formatea un valor numérico según el tipo (formato argentino)."""
    if valor is None or (isinstance(valor, float) and np.isnan(valor)):
        return "—"
    if tipo_valor == "tasa":
        num = formato_ar(valor, 2)
        if es_rango:
            return f"Prom. {num}"
        return num
    return formato_ar(valor, 0)
