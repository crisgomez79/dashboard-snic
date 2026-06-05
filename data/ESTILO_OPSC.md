# 🎨 Prompt de aplicación — Sistema de Estilo OPSC

**Para usar:** copiá este archivo entero y pegalo en una conversación de Claude Code en el otro proyecto. Claude lo va a tomar como instrucciones para aplicar el mismo sistema visual.

**Stack esperado:** Python + ReportLab + matplotlib (igual que `inf_mensual`).

---

## 🎯 Contexto

El **Observatorio Provincial de Seguridad Ciudadana (OPSC)** del Gobierno de Mendoza tiene un **Manual de Identidad Visual Institucional** que define un sistema tipográfico, una paleta cromática institucional y un comportamiento visual para los informes.

Este prompt aplica todo ese sistema a un generador de PDF en Python (ReportLab) con gráficos en matplotlib.

Manual de referencia: `MANUAL DE IDENTIDAD VISUAL INSTITUCIONAL - OPSC.pdf`, página 10 (sistema tipográfico) y página 11 (paleta cromática).

---

## ✅ Pre-requisitos en el proyecto destino

Antes de aplicar el código, asegurate que el proyecto tenga esta estructura:

```
proyecto/
├── assets/
│   ├── fonts/
│   │   ├── REM-Bold.ttf          ← títulos
│   │   ├── REM-Regular.ttf       ← subtítulos
│   │   ├── Roboto-Regular.ttf    ← cuerpo, tablas
│   │   ├── Roboto-Bold.ttf       ← destacados, headers
│   │   └── Roboto-Italic.ttf     ← notas, fuente
│   ├── portada.png               ← imagen de portada
│   ├── seccion.png               ← imagen de divisor de sección
│   ├── datos.png                 ← fondo de hojas con tabla/gráfico
│   └── cierre.png                ← imagen de cierre
```

### Si faltan las fuentes — descargar Roboto:

**Opción 1 — Navegador (más confiable):**

Abrir estas 3 URLs y descargar; mover los .ttf a `assets/fonts/`:

```
https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Regular.ttf
https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Bold.ttf
https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Italic.ttf
```

**Opción 2 — PowerShell (uno a la vez, sin cortes de línea):**

```powershell
cd <ruta-al-proyecto>\assets\fonts
Invoke-WebRequest "https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Regular.ttf" -OutFile "Roboto-Regular.ttf"
Invoke-WebRequest "https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Bold.ttf" -OutFile "Roboto-Bold.ttf"
Invoke-WebRequest "https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Italic.ttf" -OutFile "Roboto-Italic.ttf"
```

**REM** se baja desde Google Fonts (https://fonts.google.com/specimen/REM). Sólo se necesita Bold y Regular.

---

## 📐 Sistema Tipográfico OPSC (Manual, página 10)

| Categoría | Familia (fallback) | Tamaño | Peso |
|---|---|---|---|
| **Títulos** | REM ExtraBold → en práctica REM-Bold | 12pt | Extra negrita, **MAYÚSCULAS** |
| **Subtítulos** | REM Regular | 12pt | Normal |
| **Cuerpo / Tabular** | Roboto Regular | 11pt | Normal |
| **Destacado** | Roboto Bold | 11pt | Negrita |
| **Notas / Fuente** | Roboto Italic | 7pt | Cursiva |
| **Gráficos** | Roboto Bold | 12pt | Negrita (sólo para título; labels internos mantienen escala) |

### Excepciones documentadas:

- **Portada**: la jerarquía de la portada institucional usa títulos a 20pt (no 12pt). El 12pt del manual aplica al body interno del documento.
- **Tabla de ciberdelitos** (si existe): usa 7pt por restricción de ancho (7 columnas), pero respeta la familia Roboto.
- **Labels internos de gráficos matplotlib**: mantienen escala interna (5-8pt) por legibilidad. El 12pt aplica al título del gráfico (en el PDF).

---

## 🎨 Color Institucional (Manual, página 11)

```python
INSTITUTIONAL_BLUE = "#000F9F"  # Deep Ultramarine Blue
```

Este color reemplaza CUALQUIER otro azul que hubiera (típicamente `#2c3e6b` o similares) en los títulos de la versión previa.

---

## 🚀 Aplicación paso a paso al código

### Paso 1 — Constantes al tope del módulo PDF

Agregar al inicio de `pdf_generator.py` (o equivalente):

```python
# Color institucional Deep Ultramarine Blue (Manual OPSC, paleta Mendoza Gobierno)
INSTITUTIONAL_BLUE = "#000F9F"

# Tamaños del sistema tipográfico (Manual OPSC, página 10)
SIZE_TITLE = 12       # Títulos: 12pt Extra negrita MAYÚSCULAS
SIZE_SUBTITLE = 12    # Subtítulos: 12pt Normal
SIZE_BODY = 11        # Párrafo y tabular: 11pt Normal
SIZE_EMPHASIS = 11    # Destacado: 11pt Negrita
SIZE_NOTES = 7        # Fuente y notas: 7pt Normal cursiva
SIZE_CHART_TITLE = 12 # Gráficos (título): 12pt Negrita
```

### Paso 2 — Registro de fuentes

Reemplazar el método `_register_fonts` (o crearlo) con esto:

```python
def _register_fonts(self) -> None:
    """Registra las fuentes del Manual de Identidad Visual OPSC.

    Familia REM (títulos y subtítulos) y familia Roboto (cuerpo, tabulares, notas, gráficos).
    Si alguna no está disponible, cae a Helvetica como fallback.
    """
    fonts_dir = os.path.join(self.assets_dir, "fonts")

    rem_bold = os.path.join(fonts_dir, "REM-Bold.ttf")
    rem_regular = os.path.join(fonts_dir, "REM-Regular.ttf")
    roboto_regular = os.path.join(fonts_dir, "Roboto-Regular.ttf")
    roboto_bold = os.path.join(fonts_dir, "Roboto-Bold.ttf")
    roboto_italic = os.path.join(fonts_dir, "Roboto-Italic.ttf")

    self._has_rem = False
    self._has_roboto = False

    try:
        if os.path.exists(rem_bold):
            pdfmetrics.registerFont(TTFont("REM-Bold", rem_bold))
        if os.path.exists(rem_regular):
            pdfmetrics.registerFont(TTFont("REM", rem_regular))
        if os.path.exists(rem_bold) and os.path.exists(rem_regular):
            self._has_rem = True
            logger.info("Familia REM registrada")
        else:
            logger.warning("REM no encontrada en %s, usando Helvetica", fonts_dir)
    except Exception as e:
        logger.warning("Error registrando REM: %s", e)

    try:
        if os.path.exists(roboto_regular):
            pdfmetrics.registerFont(TTFont("Roboto", roboto_regular))
        if os.path.exists(roboto_bold):
            pdfmetrics.registerFont(TTFont("Roboto-Bold", roboto_bold))
        if os.path.exists(roboto_italic):
            pdfmetrics.registerFont(TTFont("Roboto-Italic", roboto_italic))
        if os.path.exists(roboto_regular) and os.path.exists(roboto_bold) and os.path.exists(roboto_italic):
            self._has_roboto = True
            logger.info("Familia Roboto registrada")
        else:
            logger.warning("Roboto no encontrada en %s, usando Helvetica", fonts_dir)
    except Exception as e:
        logger.warning("Error registrando Roboto: %s", e)
```

### Paso 3 — Propiedades semánticas de fuentes

Agregar como `@property` en la clase del generador:

```python
# ---- Familia REM: títulos y subtítulos ------------------------------
@property
def _title_font(self) -> str:
    """Fuente para títulos (REM ExtraBold, en práctica REM-Bold)."""
    return "REM-Bold" if self._has_rem else "Helvetica-Bold"

@property
def _subtitle_font(self) -> str:
    """Fuente para subtítulos (REM Regular)."""
    return "REM" if self._has_rem else "Helvetica"

# ---- Familia Roboto: cuerpo, tabular, notas, gráficos ---------------
@property
def _body_font(self) -> str:
    """Fuente para párrafo y tabular (Roboto Regular)."""
    return "Roboto" if self._has_roboto else "Helvetica"

@property
def _emphasis_font(self) -> str:
    """Fuente para texto destacado (Roboto Bold)."""
    return "Roboto-Bold" if self._has_roboto else "Helvetica-Bold"

@property
def _notes_font(self) -> str:
    """Fuente para notas y fuente (Roboto Italic)."""
    return "Roboto-Italic" if self._has_roboto else "Helvetica-Oblique"
```

### Paso 4 — Body style (en `__init__`)

```python
self._body_style = ParagraphStyle(
    "BodyText",
    parent=self._styles["Normal"],
    fontName=self._body_font,
    fontSize=SIZE_BODY,
    leading=14,
    alignment=4,  # justified
    spaceAfter=6,
)
```

---

## 📄 Portada (3 líneas centradas arriba-derecha)

Texto en azul institucional + negrita, posicionado en X=0.70 (esquina superior-derecha).

```python
def _draw_cover(self, c: canvas.Canvas, cut_date: date) -> None:
    cover_img = os.path.join(self.assets_dir, "portada.png")
    if os.path.exists(cover_img):
        c.drawImage(cover_img, 0, 0, width=PAGE_W, height=PAGE_H)

    month_name = MONTH_FULL[cut_date.month].upper()
    subtitle = f"{month_name} {cut_date.year}"

    c.setFillColor(rl_colors.HexColor(INSTITUTIONAL_BLUE))

    # Línea 1: REPORTE ESTADÍSTICO (20pt)
    c.setFont(self._title_font, 20)
    c.drawCentredString(PAGE_W * 0.70, PAGE_H * 0.82, "REPORTE ESTADÍSTICO")

    # Línea 2: MENSUAL (20pt)
    c.setFont(self._title_font, 20)
    c.drawCentredString(PAGE_W * 0.70, PAGE_H * 0.78, "MENSUAL")

    # Línea 3: Mes y año (14pt)
    c.setFont(self._title_font, 14)
    c.drawCentredString(PAGE_W * 0.70, PAGE_H * 0.73, subtitle)
```

**Ajustes comunes:**
- Mover todo el texto a la izquierda: bajar `0.70` (probar 0.55-0.65)
- Mover más arriba: subir Ys (0.85 / 0.81 / 0.76)
- Cambiar el título principal: editar las strings literales `"REPORTE ESTADÍSTICO"` y `"MENSUAL"`

---

## 🔖 Divisor de Sección (caja centrada, ~3cm hacia abajo del centro)

Texto en azul institucional + negrita. Box centrado horizontalmente, bajado del centro vertical para evitar logo institucional superior.

```python
def _draw_section_divider(self, c: canvas.Canvas, title: str, subtitle: str = "") -> None:
    section_img = os.path.join(self.assets_dir, "seccion.png")
    if os.path.exists(section_img):
        c.drawImage(section_img, 0, 0, width=PAGE_W, height=PAGE_H)

    # Caja centrada horizontalmente, ~3cm bajo el centro vertical
    box_left = PAGE_W * 0.20
    box_right = PAGE_W * 0.80
    box_width = box_right - box_left
    box_top = PAGE_H * 0.55
    box_bottom = PAGE_H * 0.25

    # Título en azul institucional + negrita
    title_style = ParagraphStyle(
        "SectionTitle",
        fontName=self._title_font,
        fontSize=SIZE_TITLE,
        leading=16,
        textColor=rl_colors.HexColor(INSTITUTIONAL_BLUE),
        alignment=1,  # 1 = centrado
    )
    p_title = Paragraph(title.upper(), title_style)
    p_tw, p_th = p_title.wrap(box_width, PAGE_H)

    # Subtítulo también en azul institucional + negrita
    p_sub = None
    p_sh = 0
    if subtitle:
        sub_style = ParagraphStyle(
            "SectionSubtitle",
            fontName=self._title_font,
            fontSize=SIZE_SUBTITLE,
            leading=15,
            textColor=rl_colors.HexColor(INSTITUTIONAL_BLUE),
            alignment=1,
        )
        p_sub = Paragraph(subtitle, sub_style)
        p_sw, p_sh = p_sub.wrap(box_width, PAGE_H)

    # Centrar verticalmente título + subtítulo dentro del recuadro
    gap = 13
    total_height = p_th + (gap + p_sh if p_sub else 0)
    start_y = box_bottom + (box_top - box_bottom) / 2 + total_height / 2

    p_title.drawOn(c, box_left, start_y - p_th)

    if p_sub:
        p_sub.drawOn(c, box_left, start_y - p_th - gap - p_sh)
```

**Reglas para ajustar la posición vertical:**
- Cada `0.01` que muevas en Y equivale a ~3 milímetros (sobre A4 de 842 pts).
- Subir el texto: aumentar `box_top` y `box_bottom` por igual (ej: 0.60/0.30 → sube ~1.5cm).
- Bajar el texto: disminuir `box_top` y `box_bottom` por igual.

---

## 📋 Títulos internos con word-wrap (sección, indicador, ciberdelitos)

**IMPORTANTE**: si los títulos son largos, NO usar `c.drawString()` (no hace wrap). Usar `Paragraph`:

```python
def _draw_section_title(self, c: canvas.Canvas, title: str) -> None:
    # Sistema OPSC: Título 12pt ExtraBold MAYÚSCULAS, color institucional, con word-wrap
    title_style = ParagraphStyle(
        "InternalSectionTitle",
        fontName=self._title_font,
        fontSize=SIZE_TITLE,
        leading=16,
        textColor=rl_colors.HexColor(INSTITUTIONAL_BLUE),
    )
    p = Paragraph(title.upper(), title_style)
    p_w, p_h = p.wrap(CONTENT_W, PAGE_H)
    p.drawOn(c, MARGIN_L, self._current_y - p_h)
    self._current_y -= p_h + 12

def _draw_indicator_title(self, c: canvas.Canvas, title: str) -> None:
    title_style = ParagraphStyle(
        "IndicatorTitle",
        fontName=self._title_font,
        fontSize=SIZE_TITLE,
        leading=16,
        textColor=rl_colors.HexColor(INSTITUTIONAL_BLUE),
    )
    p = Paragraph(title.upper(), title_style)
    p_w, p_h = p.wrap(CONTENT_W, PAGE_H)
    p.drawOn(c, MARGIN_L, self._current_y - p_h)
    self._current_y -= p_h + 4

    # ... después dibujar el subtítulo en _subtitle_font, SIZE_SUBTITLE, color negro
```

El subtítulo debajo del título de indicador va así:

```python
sub_style = ParagraphStyle(
    "Subtitle",
    fontName=self._subtitle_font,
    fontSize=SIZE_SUBTITLE,
    leading=14,
    textColor=rl_colors.black,
)
```

---

## 📊 Tablas

### Tabla estándar (4-5 columnas, ancho normal):

```python
font_bold = self._emphasis_font   # Roboto Bold
font_regular = self._body_font    # Roboto Regular

style_commands = [
    # Header (fila 0): destacado
    ("FONTNAME", (0, 0), (-1, 0), font_bold),
    ("TEXTCOLOR", (0, 0), (-1, 0), rl_colors.black),
    # Columna de descripción: destacado
    ("FONTNAME", (0, 1), (0, -1), font_bold),
    # Datos: regular
    ("FONTNAME", (1, 1), (-1, 1), font_regular),
    # Fila de porcentajes/totales: destacado
    ("FONTNAME", (1, 2), (-1, 2), font_bold),
    # Tamaño Sistema OPSC: 11pt
    ("FONTSIZE", (0, 0), (-1, -1), SIZE_BODY),
    ("ALIGN", (1, 0), (-1, -1), "CENTER"),
    ("ALIGN", (0, 0), (0, -1), "LEFT"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("GRID", (0, 0), (-1, -1), 0.5, rl_colors.HexColor("#cccccc")),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("BACKGROUND", (0, 1), (-1, 1), rl_colors.HexColor("#f0f2f5")),
]
```

### Tabla MUY angosta (7+ columnas en ancho limitado):

Bajá el `FONTSIZE` a 7pt, pero respetá la familia Roboto:

```python
("FONTSIZE", (0, 0), (-1, -1), 7),
```

---

## 📝 Notas, fuente y notas extra (Roboto Italic 7pt)

```python
# Nota al pie de tabla
c.setFont(self._notes_font, SIZE_NOTES)
c.setFillColor(rl_colors.HexColor("#666666"))
c.drawString(MARGIN_L, self._current_y, note)
self._current_y -= 10

# Línea "Fuente:..." (en Paragraph porque suele ser larga)
source_style = ParagraphStyle(
    "SourceLine",
    fontName=self._notes_font,
    fontSize=SIZE_NOTES,
    leading=9,
    textColor=rl_colors.HexColor("#666666"),
)
```

---

## 🖼️ Fondo `datos.png` en hojas de tabla/gráfico

Este es el truco más fino — el fondo `datos.png` aparece **sólo** en las páginas con tabla/gráfico, **NO** en portada, intro, divisores de sección ni cierre. Y si una hoja se desborda, el fondo se aplica también en la continuación.

### Setup en `__init__`:

```python
def __init__(self, assets_dir: str, color_config: dict):
    # ...
    # Flag para indicar si la página actual lleva fondo datos.png
    self._needs_data_bg = False
    # ...
```

### Helper:

```python
def _draw_data_background(self, c: canvas.Canvas) -> None:
    """Dibuja datos.png como fondo en hojas de indicadores."""
    data_bg = os.path.join(self.assets_dir, "datos.png")
    if os.path.exists(data_bg):
        c.drawImage(data_bg, 0, 0, width=PAGE_W, height=PAGE_H)
```

### Hook en el manejo de salto de página:

```python
def _check_page_break(self, c: canvas.Canvas, needed_height: float) -> None:
    """Si no hay espacio suficiente, hace salto de página.

    Si self._needs_data_bg está activo, vuelve a pintar datos.png en la nueva página.
    """
    if self._current_y - needed_height < MARGIN_B:
        c.showPage()
        self._current_y = PAGE_H - MARGIN_T
        if self._needs_data_bg:
            self._draw_data_background(c)
```

### Activación/desactivación del flag en el flujo principal:

```python
def generate_pdf(self, ...):
    # ...

    # 1. Portada (sin fondo de datos)
    self._needs_data_bg = False
    self._draw_cover(c, cut_date)

    # 2. Introducción (sin fondo)
    c.showPage()
    self._current_y = PAGE_H - MARGIN_T
    self._needs_data_bg = False
    self._draw_section_title(c, "Introducción")
    self._draw_text_block(c, intro_text)

    # 3. Secciones con indicadores
    for section in sections_data:
        # Divisor de sección (sin fondo)
        c.showPage()
        self._current_y = PAGE_H - MARGIN_T
        self._needs_data_bg = False
        self._draw_section_divider(c, section.title, section.subtitle)

        # Páginas de indicadores (CON fondo)
        c.showPage()
        self._current_y = PAGE_H - MARGIN_T
        self._needs_data_bg = True
        self._draw_data_background(c)

        for indicador in section.accumulated:
            # ... dibujar título, tabla, gráfico, texto
            pass

    # 4. Cierre (sin fondo)
    c.showPage()
    self._needs_data_bg = False
    self._draw_closing(c)
```

Si tenés páginas extra de detalle (ej: ciberdelitos), agregar al inicio de esa función:

```python
c.showPage()
self._current_y = PAGE_H - MARGIN_T
self._needs_data_bg = True
self._draw_data_background(c)
```

---

## 📈 Gráficos con matplotlib (Roboto Bold en labels)

Aplicar familia Roboto Bold a TODOS los labels internos del gráfico, manteniendo tamaños actuales (no forzar 12pt internamente porque rompe la legibilidad).

### Helper al tope del módulo de gráficos:

```python
from matplotlib import font_manager

def _resolve_chart_font(assets_dir: str | None = None) -> dict:
    """Devuelve kwargs de fuente para matplotlib (familia Roboto Bold OPSC, con fallback)."""
    if assets_dir is None:
        here = os.path.dirname(os.path.abspath(__file__))
        # Ajustar según profundidad de tu módulo
        assets_dir = os.path.normpath(os.path.join(here, "..", "..", "..", "..", "assets"))

    roboto_bold_path = os.path.join(assets_dir, "fonts", "Roboto-Bold.ttf")
    if os.path.exists(roboto_bold_path):
        try:
            font_manager.fontManager.addfont(roboto_bold_path)
            return {"family": "Roboto", "weight": "bold"}
        except Exception as e:
            logger.warning("No se pudo registrar Roboto en matplotlib: %s", e)
    return {"family": "sans-serif", "weight": "bold"}
```

### Uso dentro de la función que genera el gráfico:

```python
font_kwargs = _resolve_chart_font()

# Etiquetas de valor sobre puntos
ax.text(i, val, str(val), ha="center", va="bottom",
        fontsize=5, color="#333333", **font_kwargs)

# Etiquetas eje X
ax.set_xticklabels(tick_labels, fontsize=6, ha="center", **font_kwargs)

# Label eje Y
ax.set_ylabel("Frecuencia", fontsize=8, **font_kwargs)

# Aplicar a ticks del eje Y
for tick in ax.get_yticklabels():
    tick.set_fontfamily(font_kwargs["family"])
    tick.set_fontweight(font_kwargs["weight"])

# Leyenda
legend = ax.legend(fontsize=7, loc="upper center",
                   bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
for text in legend.get_texts():
    text.set_fontfamily(font_kwargs["family"])
    text.set_fontweight(font_kwargs["weight"])
```

### Título del gráfico (dibujado en el PDF, NO en matplotlib):

```python
# Sistema OPSC: subtítulo del gráfico = nombre/período/jurisdicción → REM Regular 12pt
chart_title_style = ParagraphStyle(
    "ChartTitle",
    fontName=self._subtitle_font,
    fontSize=SIZE_SUBTITLE,
    leading=14,
    textColor=rl_colors.black,
)
```

---

## 🎨 Paleta cromática institucional (Manual, página 11)

Tres colores principales:

```python
DEEP_ULTRAMARINE_BLUE = "#000F9F"  # Confianza, Integridad, Estabilidad
VIVID_SKY_BLUE = "#3CB4E5"         # Pureza, Sabiduría
SAND_BEIGE = "#D5BA8C"             # Mérito, Elegancia
```

### Paletas secuenciales por núcleo temático (Manual, páginas 14 y 16):

| Núcleo | Color base |
|---|---|
| Muertes Violentas | `#8C2D2D` (rojo) |
| Violencias | `#7A5195` (púrpura) |
| Robo y Hurto | `#2C6DA4` (azul) |
| Ciberdelitos | `#2F7F7F` (verde azulado) |
| Victimización / Percepción | `#C17C2A` (naranja) |
| Sistema de Patrullaje | `#3B8F6B` (verde) |
| Gestión de Seguridad | `#4C6F91` (azul grisáceo) |
| Seguridad Vial | `#C65A1E` (naranja rojizo) |

---

## 🚨 Decisiones de diseño importantes (NO ignorar)

1. **Fallback de fuentes**: las flechas del manual (REM → DIN → Segoe UI) son **conceptuales**, no automáticas. ReportLab NO tiene fallback CSS-style. Si REM no está, va a Helvetica como fallback técnico.

2. **REM ExtraBold**: el manual pide peso 800 (Extra Bold). Google Fonts solo provee REM-Bold (peso 700) como archivo estático. **Usamos REM-Bold como aproximación pragmática** — la diferencia visual en 12pt MAYÚSCULAS es mínima.

3. **Color de títulos**: si el código previo usa `#2c3e6b` u otros azules, reemplazar por `#000F9F` (Deep Ultramarine Blue institucional).

4. **Title-case en títulos**: el manual dice MAYÚSCULAS. Aplicar `.upper()` o pasar el texto ya en mayúsculas. **Todo el texto en categoría "Título" debe ir en mayúsculas**.

5. **Subtítulos**: el manual dice "Normal" (Regular), pero si el fondo es claro y el texto se ve poco contrastado, podés pasarlo a Bold (como hicimos en portada y secciones).

6. **Tabla con muchas columnas**: si 11pt no entra en el ancho disponible, bajá el tamaño pero **mantené la familia Roboto**. No vale violar la familia.

7. **Gráficos**: el manual dice "12pt Bold" para gráficos. En matplotlib eso aplica al título del gráfico (que está en el PDF), NO a los labels internos. **NO forzar 12pt en labels internos** — se rompe la legibilidad.

8. **Fondo `datos.png`**: aplica SOLO a páginas con tabla/gráfico. Usar el flag `_needs_data_bg` para que también pinte el fondo cuando una hoja se desborda y genera nueva página.

---

## ✅ Checklist de aplicación

Cuando termines de aplicar el sistema, verificá:

- [ ] Las 5 fuentes están en `assets/fonts/`
- [ ] `_register_fonts()` registra REM-Bold, REM, Roboto, Roboto-Bold, Roboto-Italic
- [ ] Las propiedades `_title_font`, `_subtitle_font`, `_body_font`, `_emphasis_font`, `_notes_font` existen
- [ ] `INSTITUTIONAL_BLUE = "#000F9F"` está al tope del módulo
- [ ] Las constantes `SIZE_TITLE`, `SIZE_SUBTITLE`, `SIZE_BODY`, `SIZE_NOTES` existen
- [ ] Portada: 3 líneas, azul institucional, posición arriba-derecha
- [ ] Divisores: caja centrada con texto en azul + negrita
- [ ] Títulos internos: usan `Paragraph` con word-wrap (no `drawString`)
- [ ] Títulos internos: MAYÚSCULAS + color institucional
- [ ] Tablas: Roboto 11pt cuerpo, Roboto Bold 11pt destacados
- [ ] Notas y línea de fuente: Roboto Italic 7pt
- [ ] Body style: Roboto 11pt justificado
- [ ] Gráficos: familia Roboto Bold en labels
- [ ] Fondo `datos.png` aparece en hojas con tabla/gráfico
- [ ] Fondo `datos.png` NO aparece en portada, intro, divisores, cierre

---

## 📖 Referencias

- Manual de Identidad Visual Institucional OPSC: `MANUAL DE IDENTIDAD VISUAL INSTITUCIONAL - OPSC.pdf`
- Roboto (Google): https://fonts.google.com/specimen/Roboto
- REM (Google): https://fonts.google.com/specimen/REM
- ReportLab User Guide: https://www.reportlab.com/docs/reportlab-userguide.pdf

---

**Listo. Pegando este archivo en Claude Code en el otro proyecto, debería poder aplicar todo el sistema OPSC en una sola conversación.**
