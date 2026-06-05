"""Configuración del Dashboard SNIC - Colores, categorías, constantes."""

import os

# =============================================================================
# RUTAS
# =============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
EXCEL_PATH = os.path.join(DATA_DIR, "snic_pcias_ años_2000_2024.xlsx")
EXCEL_NACIONAL_PATH = os.path.join(DATA_DIR, "snic-pais.xlsx")
GEOJSON_PATH = os.path.join(DATA_DIR, "argentina-provincias.geojson")

# =============================================================================
# COLORES INSTITUCIONALES
# =============================================================================
COLORES = {
    "primario": "#000F9F",        # Deep Ultramarine Blue (institucional OPSC)
    "secundario": "#2C6DA4",      # Azul medio
    "acento": "#3CB4E5",          # Vivid Sky Blue
    "arena": "#D5BA8C",           # Sand Beige (acento institucional)
    "mendoza": "#000F9F",         # Mendoza (provincia destacada) - azul institucional
    "mendoza_claro": "#6E7AD0",   # Tinte claro de Mendoza
    "nacional": "#3CB4E5",        # Celeste para promedio nacional
    "fondo": "#F8F9FA",           # Fondo claro
    "texto": "#2C3E50",           # Texto oscuro
    "texto_claro": "#7F8C8D",     # Texto secundario
    "borde": "#DEE2E6",           # Bordes
    "exito": "#27AE60",           # Verde - por debajo del promedio
    "advertencia": "#F39C12",     # Amarillo - en la media
    "peligro": "#E74C3C",         # Rojo - por encima del promedio
    "positivo": "#27AE60",        # Verde para variación positiva (baja del delito)
    "negativo": "#E74C3C",        # Rojo para variación negativa (suba del delito)
}

# Escala de colores para mapa coroplético.
# Blues custom que ARRANCA en un azul claro VISIBLE (no en blanco como el "Blues"
# nativo) para que las provincias de valor bajo se distingan entre sí, y termina
# en el ultramar institucional. Es LINEAL y fiel al dato: la leyenda muestra el
# valor real, NO se recorta el outlier (ej: Buenos Aires sigue siendo el más oscuro).
ESCALA_MAPA = [
    [0.0, "#CDE0F5"],   # azul claro visible (antes casi blanco)
    [0.25, "#8FB8E8"],
    [0.5, "#5189D6"],
    [0.75, "#1E47B8"],
    [1.0, "#000F9F"],   # Deep Ultramarine institucional
]

# =============================================================================
# PROVINCIAS ARGENTINAS (con población estimada 2024 para cálculo de tasas)
# =============================================================================
PROVINCIAS = {
    "Buenos Aires": 17_740_000,
    "CABA": 3_120_000,
    "Catamarca": 430_000,
    "Chaco": 1_220_000,
    "Chubut": 620_000,
    "Córdoba": 3_800_000,
    "Corrientes": 1_130_000,
    "Entre Ríos": 1_400_000,
    "Formosa": 620_000,
    "Jujuy": 790_000,
    "La Pampa": 370_000,
    "La Rioja": 400_000,
    "Mendoza": 2_010_000,
    "Misiones": 1_280_000,
    "Neuquén": 720_000,
    "Río Negro": 760_000,
    "Salta": 1_440_000,
    "San Juan": 810_000,
    "San Luis": 530_000,
    "Santa Cruz": 380_000,
    "Santa Fe": 3_560_000,
    "Santiago del Estero": 1_030_000,
    "Tierra del Fuego": 190_000,
    "Tucumán": 1_720_000,
}

PROVINCIA_PRINCIPAL = "Mendoza" # Provincia destacada en el dashboard la que se compara el resto del país y se muestra en primer lugar en KPIs y gráficos. La puede cambiarse a cualquier provincia del diccionario PROVINCIAS.
TOTAL_PROVINCIAS = len(PROVINCIAS)

# =============================================================================
# CATEGORÍAS DE DELITOS
# =============================================================================
CATEGORIAS_DELITOS = {
    "Muertes Violentas": [
        "Homicidios dolosos",
        "Muertes en accidentes viales",
        "Homicidios culposos por otros hechos",
        "Suicidios (consumados)",
    ],
    "Violencias": [
        "Lesiones dolosas",
        "Lesiones culposas en Accidentes Viales",
        "Lesiones culposas por otros hechos",
        "Otros delitos contra las personas",
        "Amenazas",
    ],
    "Delitos Sexuales": [
        "Abusos sexuales con acceso carnal (violaciones)",
        "Tentativa de abuso sexual con acceso carnal",
        "Abuso sexual simple",
        "Abuso sexual agravado",
        "Ciberdelitos sexuales vinculados a menores",
        "Otros delitos contra la integridad sexual",
    ],
    "Robos": [
        "Robos (excluye los agravados por el resultado de lesiones y/o muertes)",
        "Tentativas de robo (excluye las agravadas por el res. de lesiones y/o muerte)",
        "Robos agravados por el resultado de lesiones y/o muertes",
        "Tentativas de robo agravado por el resultado de lesiones y/o muertes",
    ],
    "Hurtos": [
        "Hurtos",
        "Tentativas de hurto",
    ],
    "Estafas y delitos informáticos": [
        "Estafas y defraudaciones (no incluye virtuales) y usura",
        "Estafas y defraudaciones asistidas virtualmente",
        "Acceso ilegal a sistemas informáticos y daños informáticos",
    ],
    "Estupefacientes": [
        "Ley 23.737 (estupefacientes)",
        "Siembra y producción de estupefacientes",
        "Comercialización y entrega de estupefacientes",
        "Tenencia o entrega atenuada de estupefacientes",
        "Desvío de Importación de estupefacientes",
        "Organización y financiación de estupefacientes",
        "Tenencia simple de estupefacientes",
        "Tenencia simple atenuada para uso personal de estupefacientes",
        "Confabulación de estupefacientes",
        "Contrabando de estupefacientes",
        "Otros delitos previstos en la ley 23.737",
    ],
    "Armas y Seguridad Publica": [
        "Delitos contra la seguridad pública",
        "Fabricación adquisición transferencia y tenencia de explosivos y otros materiales peligrosos",
        "Tenencia ilegal de armas de fuego",
        "Portación ilegal de armas de fuego",
        "Acopio y fabricación ilegal de armas piezas y municiones",
        "Entrega y comercialización ilegal de armas de fuego",
        "Omisión adulteración y supresión de marcaje",
    ],
    "Explotacion y Trata": [
        "Trata de personas simple",
        "Trata de personas agravado",
    ],
    "Delitos contra la Administracion y Orden Publico": [
        "Delitos contra la administración pública",
        "Delitos contra los poderes públicos y el orden constitucional",
        "Delitos contra el orden público",
        "Delitos contra la seguridad de la nación",
        "Delitos contra la fe pública",
    ],
    "Otros": [
        "Delitos previstos en otras leyes",
        "Homicidios dolosos en grado de tentativa",
        "Delitos contra el honor",
        "Delitos contra el estado civil",
        "Otros delitos contra la libertad",
        "Extorsiones",
        "Secuestros extorsivos",
        "Daños (no incluye informáticos)",
        "Otros delitos contra la propiedad",
        "Otros delitos contra la seguridad pública",
        "Ley de residuos peligrosos",
        "Ley de fauna",
        "Delitos migratorios",
        "Obstrucción del código aduanero",
        "Contrabando Simple",
        "Contrabando Agravado",
        "Contrabando de elementos nucleares agresivos químicos armas y municiones",
        "Otros delitos previstos en leyes especiales",
        "Contravenciones",
        "Delitos contra el orden económico y financiero",
    ],
}

# Lista plana de todos los delitos
TODOS_LOS_DELITOS = []
for delitos in CATEGORIAS_DELITOS.values():
    TODOS_LOS_DELITOS.extend(delitos)

# Mapeo delito -> categoría
DELITO_A_CATEGORIA = {}
for cat, delitos in CATEGORIAS_DELITOS.items():
    for d in delitos:
        DELITO_A_CATEGORIA[d] = cat

# Códigos PADRE "desagregados": sus hijos están repartidos en varias categorías
# (ej: 21 → Estafas y delitos informáticos + Otros; 14 → Explotación y Trata + Otros;
#  22 → Armas + Otros).
# En las vistas POR CATEGORÍA el padre consolidado NO se usa (se usan los hijos), para
# que las categorías no se solapen. En la vista "Todos" el padre SÍ se usa (total país
# consolidado, disponible en todos los años).
PADRES_DESAGREGADOS = {"14", "21", "22"}

# =============================================================================
# DELITOS CON DATOS DE VÍCTIMAS
# =============================================================================
# Códigos de 2 dígitos que reportan víctimas (cod_delito_2d < 12 o == 31)
CODIGOS_CON_VICTIMAS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 31]

# Nombres de delitos que tienen datos de víctimas
DELITOS_CON_VICTIMAS = [
    "Homicidios dolosos",
    "Homicidios dolosos en grado de tentativa",
    "Muertes en accidentes viales",
    "Homicidios culposos por otros hechos",
    "Lesiones dolosas",
    "Lesiones culposas en accidentes de tránsito",
    "Lesiones culposas por otros hechos",
    "Otros delitos contra las personas",
    "Delitos contra el honor",
    "Abuso sexual con acceso carnal (violaciones)",
    "Tentativa de abuso sexual con acceso carnal",
    "Abuso sexual simple",
    "Abuso sexual agravado",
    "Ciberdelitos sexuales vinculados a menores",
    "Otros delitos contra la integridad sexual",
    "Suicidios (consumados)",
]


def tiene_victimas(nombre_delito):
    """Retorna True si el delito tiene datos de víctimas."""
    return nombre_delito in DELITOS_CON_VICTIMAS


def es_subcodigo(cod_delito):
    """Retorna True si el código de delito es un sub-código (contiene '_')."""
    return "_" in str(cod_delito)


# =============================================================================
# CONFIGURACIÓN DE FORMATO (convención argentina: punto=miles, coma=decimales)
# =============================================================================
FACTOR_TASA = 100_000           # Tasa cada 100.000 habitantes


def formato_ar(valor, decimales=0, signo=False):
    """Formatea un número con convención argentina (punto=miles, coma=decimales).

    Ejemplos: 4312.5 → '4.312,50' (decimales=2), 1234 → '1.234' (decimales=0).
    Con signo=True: +3.2 → '+3,2', -1.5 → '-1,5'.
    """
    if signo:
        texto = f"{valor:+,.{decimales}f}"
    else:
        texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")

# =============================================================================
# VALORES POR DEFECTO DE FILTROS
# =============================================================================
DEFAULTS = {
    "metrica": "hechos",
    "valor": "tasa",
    "categoria": "Todas",
    "delito": "Todos",
    "provincia": "Mendoza",
    "comparar_con": [],
    "anio_inicio": 2015,
    "anio_fin": 2024,
}

# =============================================================================
# CONFIGURACIÓN DEL SERVIDOR
# =============================================================================
HOST = "0.0.0.0"
PORT = 8050
PORT_DEPTOS = 8051
DEBUG = os.getenv("DASH_DEBUG", "true").lower() == "true"

# URL base del dashboard departamental (usada en header y callbacks de redirección).
# En desarrollo apunta a localhost; en DEPLOY hay que setear la variable de entorno
# DASHBOARD_DEPTOS_URL con la URL pública/interna real del dashboard departamental
# (ej: https://snic-departamentos.tu-servidor.gob.ar). Si no se setea, el botón
# "Ver Departamentos" apuntaría al localhost del visitante y NO funcionaría.
DASHBOARD_DEPTOS_URL = os.getenv(
    "DASHBOARD_DEPTOS_URL", f"http://localhost:{PORT_DEPTOS}"
)
