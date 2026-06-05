"""Configuracion del Dashboard Departamental SNIC.

Reutiliza la configuracion del dashboard provincial y agrega
lo necesario para el nivel departamental.
"""

import os

# Reutilizar toda la configuracion del dashboard principal
from config import (
    COLORES, ESCALA_MAPA, CATEGORIAS_DELITOS, TODOS_LOS_DELITOS,
    DELITO_A_CATEGORIA, DELITOS_CON_VICTIMAS, CODIGOS_CON_VICTIMAS,
    tiene_victimas, es_subcodigo, FACTOR_TASA, formato_ar, PROVINCIAS,
)

# =============================================================================
# RUTAS
# =============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
EXCEL_DEPTOS_PATH = os.path.join(DATA_DIR, "snic_departamentos_2000_2024.xlsx")
GEOJSON_DEPTOS_DIR = os.path.join(DATA_DIR, "departamentos_argentina-master")

# =============================================================================
# MAPEO DE NOMBRES DE PROVINCIA -> ARCHIVO GEOJSON
# =============================================================================
# Los archivos GeoJSON tienen nombres como "departamentos-mendoza.json"
# Este mapeo convierte el nombre de la provincia al nombre del archivo
PROVINCIA_A_GEOJSON = {
    "Buenos Aires": "departamentos-buenos_aires.json",
    "CABA": "departamentos-ciudad_autonoma_de_buenos_aires.json",
    "Catamarca": "departamentos-catamarca.json",
    "Chaco": "departamentos-chaco.json",
    "Chubut": "departamentos-chubut.json",
    "Córdoba": "departamentos-cordoba.json",
    "Corrientes": "departamentos-corrientes.json",
    "Entre Ríos": "departamentos-entre_rios.json",
    "Formosa": "departamentos-formosa.json",
    "Jujuy": "departamentos-jujuy.json",
    "La Pampa": "departamentos-la_pampa.json",
    "La Rioja": "departamentos-la_rioja.json",
    "Mendoza": "departamentos-mendoza.json",
    "Misiones": "departamentos-misiones.json",
    "Neuquén": "departamentos-neuquen.json",
    "Río Negro": "departamentos-rio_negro.json",
    "Salta": "departamentos-salta.json",
    "San Juan": "departamentos-san_juan.json",
    "San Luis": "departamentos-san_luis.json",
    "Santa Cruz": "departamentos-santa_cruz.json",
    "Santa Fe": "departamentos-santa_fe.json",
    "Santiago del Estero": "departamentos-santiago_del_estero.json",
    "Tierra del Fuego": "departamentos-tierra_del_fuego.json",
    "Tucumán": "departamentos-tucuman.json",
}


def _quitar_acentos(texto):
    """Quita acentos/tildes/dieresis de un texto."""
    import unicodedata
    if not isinstance(texto, str):
        return texto
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def cargar_geojson_provincia(provincia):
    """Carga el GeoJSON de departamentos de una provincia.

    Normaliza los nombres de departamentos (quita acentos, dieresis)
    agregando la propiedad 'departamento_norm' a cada feature.

    Retorna (geojson_dict, exito: bool).
    """
    import json
    archivo = PROVINCIA_A_GEOJSON.get(provincia)
    if not archivo:
        return None, False
    ruta = os.path.join(GEOJSON_DEPTOS_DIR, archivo)
    if os.path.exists(ruta):
        with open(ruta, "r", encoding="utf-8") as f:
            geojson = json.load(f)
        # Agregar propiedad normalizada a cada feature
        for feature in geojson.get("features", []):
            nombre = feature.get("properties", {}).get("departamento", "")
            feature["properties"]["departamento_norm"] = _quitar_acentos(nombre.upper().strip())
        return geojson, True
    return None, False


# =============================================================================
# CONFIGURACION DEL SERVIDOR (puerto diferente al dashboard principal)
# =============================================================================
HOST = "0.0.0.0"
PORT = 8051
DEBUG = os.getenv("DASH_DEBUG", "true").lower() == "true"

# =============================================================================
# VALORES POR DEFECTO DE FILTROS
# =============================================================================
DEFAULTS = {
    "metrica": "hechos",
    "valor": "tasa",
    "categoria": "Todas",
    "delito": "Todos",
    "provincia": "Mendoza",
    "departamento": [],
    "anio_inicio": 2015,
    "anio_fin": 2024,
}
