"""Componente de mapa coroplético (integrado en graficos.py, helpers aquí)."""

# El mapa se renderiza como dcc.Graph en graficos.py.
# Este módulo provee helpers para el GeoJSON.

import json
import os
from config import GEOJSON_PATH


def cargar_geojson():
    """Carga el GeoJSON de provincias argentinas.

    Retorna (geojson, es_fallback): el GeoJSON y un booleano que indica
    si se usó el mapa simplificado por no encontrar el archivo real.
    """
    if os.path.exists(GEOJSON_PATH):
        with open(GEOJSON_PATH, "r", encoding="utf-8") as f:
            return json.load(f), False
    return _geojson_fallback(), True


def _geojson_fallback():
    """GeoJSON simplificado de provincias argentinas (puntos centrales).

    Cuando no hay archivo GeoJSON disponible, se usa un mapa de puntos.
    """
    # Coordenadas centrales aproximadas de cada provincia
    provincias_coords = {
        "Buenos Aires": [-36.6, -60.0],
        "CABA": [-34.6, -58.4],
        "Catamarca": [-28.5, -65.8],
        "Chaco": [-26.4, -60.4],
        "Chubut": [-43.8, -69.0],
        "Córdoba": [-31.4, -64.2],
        "Corrientes": [-28.8, -57.9],
        "Entre Ríos": [-32.0, -59.2],
        "Formosa": [-24.9, -59.9],
        "Jujuy": [-23.3, -65.7],
        "La Pampa": [-36.6, -66.0],
        "La Rioja": [-29.4, -66.9],
        "Mendoza": [-34.0, -68.5],
        "Misiones": [-27.4, -54.9],
        "Neuquén": [-38.9, -70.0],
        "Río Negro": [-40.8, -67.0],
        "Salta": [-24.8, -65.4],
        "San Juan": [-30.9, -69.2],
        "San Luis": [-33.8, -66.0],
        "Santa Cruz": [-48.8, -70.0],
        "Santa Fe": [-31.6, -60.7],
        "Santiago del Estero": [-27.8, -64.3],
        "Tierra del Fuego": [-54.3, -68.3],
        "Tucumán": [-26.8, -65.2],
    }

    features = []
    for nombre, coords in provincias_coords.items():
        # Crear un polígono cuadrado pequeño alrededor del punto central
        lat, lon = coords
        d = 0.8  # grados de offset
        feature = {
            "type": "Feature",
            "properties": {"nombre": nombre},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [lon - d, lat - d],
                    [lon + d, lat - d],
                    [lon + d, lat + d],
                    [lon - d, lat + d],
                    [lon - d, lat - d],
                ]],
            },
        }
        features.append(feature)

    return {"type": "FeatureCollection", "features": features}
