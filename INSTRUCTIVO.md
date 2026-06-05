# Instructivo - Dashboard SNIC

## Observatorio Provincial de Seguridad Ciudadana
### Ministerio de Seguridad y Justicia - Provincia de Mendoza

---

## Introduccion

Este dashboard permite analizar las estadisticas criminales del Sistema Nacional de Informacion Criminal (SNIC) de Argentina. Los datos abarcan desde el ano 2000 hasta el 2024 e incluyen las 24 provincias del pais.

El objetivo es facilitar la comparacion de indicadores delictivos de una provincia (por defecto Mendoza) contra el promedio nacional y el resto de las provincias.

---

## Fuentes de datos

- **Datos provinciales:** Archivo Excel del SNIC con hechos, victimas y tasas por provincia, ano y tipo de delito.
- **Datos nacionales:** Archivo Excel con tasas y cantidades totales del pais por delito y ano.
- **Tasas:** Expresadas cada 100.000 habitantes. Permiten comparar provincias de distinta poblacion en igualdad de condiciones.

---

## Filtros

Los filtros estan ubicados en la parte superior del dashboard. Al modificar cualquiera de ellos, todos los graficos, KPIs y la tabla se actualizan automaticamente.

### Metrica
- **Hechos:** Cantidad de hechos delictivos registrados (denuncias/casos).
- **Victimas:** Cantidad de victimas involucradas. Solo algunos delitos tienen datos de victimas (homicidios, lesiones, delitos sexuales, suicidios). Los demas muestran "—".

### Valor
- **Tasa (c/100k):** Cantidad cada 100.000 habitantes. Permite comparar provincias de distinto tamano de poblacion. Es la forma mas justa de comparar.
- **Cantidad:** Numero absoluto (total de hechos o victimas). Util para conocer el volumen real, pero no es comparable directamente entre provincias grandes y chicas.

### Categoria
Agrupa los delitos en 11 categorias tematicas:

| Categoria | Que incluye |
|-----------|-------------|
| Muertes Violentas | Homicidios dolosos, muertes en accidentes viales, homicidios culposos por otros hechos, suicidios |
| Violencias | Lesiones dolosas, lesiones culposas (transito y otros), otros delitos contra personas, amenazas |
| Delitos Sexuales | Violaciones, tentativa, abuso sexual simple y agravado, ciberdelitos sexuales, otros |
| Robos | Robos, tentativas de robo, robos agravados por lesiones/muertes |
| Hurtos | Hurtos y tentativas de hurto |
| Estafas y delitos informáticos | Estafas (presenciales y virtuales), acceso ilegal a sistemas informaticos |
| Estupefacientes | Produccion, comercializacion, tenencia, contrabando y otros delitos de drogas |
| Armas y Seguridad Publica | Tenencia, portacion, fabricacion y comercio ilegal de armas |
| Explotacion y Trata | Trata de personas simple y agravada |
| Delitos contra la Administracion y Orden Publico | Delitos contra la administracion publica, orden publico, seguridad de la nacion, fe publica |
| Otros | Delitos contra el honor, extorsiones, danos, delitos migratorios, contrabando, y otros |

- **Todas:** Muestra todos los delitos de todas las categorias.
- Al seleccionar una categoria, el filtro de **Delito** se actualiza mostrando solo los delitos de esa categoria.

### Delito
- **Todos:** Suma todos los delitos (o los de la categoria seleccionada).
- Permite elegir un delito especifico por su nombre. Cada delito muestra su codigo SNIC entre parentesis.
- Los delitos que no tienen datos de victimas se indican con "(sin victimas)".

### Provincia
- **Mendoza** (por defecto): Muestra los datos de Mendoza en el primer KPI y en los graficos.
- Se puede cambiar a cualquiera de las 24 provincias.
- **Total Pais:** Muestra los datos nacionales globales en vez de una provincia individual.

### Comparar con
- Permite seleccionar una o mas provincias adicionales para comparar en el grafico de Evolucion Temporal.
- Se muestran como lineas adicionales en el grafico.

### Desde / Hasta (rango de anos)
- Define el periodo de analisis.
- Si se selecciona un solo ano (Desde = Hasta), se muestran los datos de ese ano.
- Si se selecciona un rango (ej: 2015 a 2024), las tasas se promedian entre los anos y las cantidades se suman.

---

## Tarjetas KPI

Son las 4 tarjetas con numeros grandes que aparecen debajo de los filtros. Resumen los indicadores clave.

### Tarjeta 1: Provincia seleccionada (ej. MENDOZA)
- **Que muestra:** El valor de la metrica seleccionada para la provincia elegida en el periodo indicado.
- **Variacion:** Porcentaje de cambio respecto al periodo anterior de igual duracion. Si no hay datos suficientes para comparar (porque el rango es muy amplio), muestra "Sin datos para comparar".
- **Semaforo (borde de color):**
  - Verde: La provincia esta mas de un 10% por debajo del promedio nacional (bueno).
  - Amarillo: La provincia esta dentro del +/- 10% del promedio nacional.
  - Rojo: La provincia supera en mas de un 10% al promedio nacional (preocupante).

### Tarjeta 2: TOTAL PAIS
- **Que muestra:** El valor nacional para los mismos filtros.
- **Variacion:** Cambio porcentual respecto al periodo anterior.
- **Semaforo:** Neutro (gris), sirve de referencia.

### Tarjeta 3: RANKING
- **Que muestra:** La posicion de la provincia seleccionada entre las 24 provincias, ordenadas de mayor a menor valor.
- **Ejemplo:** "2 de 24 provincias" significa que la provincia es la 2da con mayor valor.
- **Semaforo:**
  - Rojo: Puesto 1 a 8 (esta entre las peores).
  - Amarillo: Puesto 9 a 16.
  - Verde: Puesto 17 a 24 (esta entre las mejores).
- Si se selecciona "Total Pais", muestra "—" porque no aplica ranking.

### Tarjeta 4: VARIACION INTERANUAL
- **Que muestra:** El porcentaje de cambio entre el ultimo ano seleccionado y el ano inmediatamente anterior.
- **Ejemplo:** Si el rango es 2015-2024, compara 2024 vs 2023. Si el ano es solo 2020, compara 2020 vs 2019.
- **Semaforo:**
  - Verde: Baja mayor al 2% (mejora).
  - Amarillo: Cambio entre -2% y +2% (estable).
  - Rojo: Suba mayor al 2% (empeora).

### Nota sobre "Prom."
Cuando se selecciona un rango de anos y el valor es "Tasa", los KPIs muestran "Prom." antes del numero. Esto indica que es el **promedio de las tasas** de esos anos, no la suma. Las tasas no se pueden sumar entre anos porque cada ano tiene su propia poblacion.

---

## Graficos

### 1. Mapa por Provincia
- **Que muestra:** Mapa de Argentina coloreado segun el valor de la metrica en cada provincia.
- **Como leerlo:** Cuanto mas oscuro el azul, mayor es el valor (mas hechos/victimas o mayor tasa).
- **Interaccion:** Pasar el mouse sobre una provincia muestra el valor exacto.

### 2. Evolucion Temporal
- **Que muestra:** Como cambia la metrica a lo largo de los anos para la provincia seleccionada.
- **Linea punteada azul:** Promedio nacional (referencia).
- **Linea roja gruesa:** Provincia seleccionada (ej. Mendoza).
- **Lineas finas de colores:** Provincias adicionales elegidas en "Comparar con".
- **Como leerlo:** Si la linea roja esta por encima de la punteada azul, la provincia tiene valores mas altos que el promedio nacional.

### 3. Comparativa Provincial
- **Que muestra:** Barras horizontales con el valor de cada una de las 24 provincias, ordenadas de menor a mayor.
- **Barra roja:** Provincia seleccionada (resaltada).
- **Barras azules:** Resto de las provincias.
- **Linea vertical punteada:** Promedio nacional.
- **Como leerlo:** Las provincias a la derecha de la linea punteada estan por encima del promedio nacional.

### 4. Top Delitos
- **Que muestra:** Los delitos con mayor valor, ordenados de mayor a menor.
- **Selector "Top 10 / Todos":** Permite ver solo los 10 principales o todos los delitos.
- **Barras azules:** Delitos que tienen datos de victimas.
- **Barras grises:** Delitos que NO tienen datos de victimas.
- **Codigo SNIC:** Cada barra muestra el codigo numerico del SNIC antes del nombre del delito.

### 5. Victimas por Genero
- **Que muestra:** Grafico de dona con la distribucion de victimas por genero.
- **Azul:** Masculino.
- **Rojo:** Femenino.
- **Gris:** Sin dato de genero.
- **Centro:** Total de victimas.
- Solo se muestra cuando hay datos de victimas para el delito seleccionado.

### 6. Variacion Interanual
- **Que muestra:** Barras con el porcentaje de cambio de un ano al siguiente.
- **Barras verdes (hacia abajo):** El delito bajo ese ano respecto al anterior (bueno).
- **Barras rojas (hacia arriba):** El delito subio ese ano respecto al anterior (malo).
- **Linea negra en 0%:** Referencia de "sin cambio".

### 7. Perfil Delictivo (Radar)
- **Que muestra:** Comparacion del "perfil" de la provincia vs el promedio nacional en las 11 categorias de delitos.
- **Area roja:** Provincia seleccionada.
- **Area azul:** Promedio nacional.
- **Como leerlo:** Donde el area roja sobresale del area azul, la provincia tiene una tasa proporcionalmente mayor que la media nacional en esa categoria. Los valores estan normalizados (0 a 100) para poder comparar categorias de magnitudes diferentes.

---

## Tabla Detallada

Muestra los datos en formato tabla con las siguientes columnas:

| Columna | Descripcion |
|---------|-------------|
| Delito | Nombre del delito |
| Hechos | Cantidad total de hechos registrados |
| Tasa Hechos | Tasa de hechos cada 100.000 hab. (si es rango de anos, dice "Tasa Prom. Hechos") |
| Victimas | Cantidad total de victimas ("—" si el delito no registra victimas) |
| Tasa Victimas | Tasa de victimas cada 100.000 hab. ("—" si no hay datos) |
| Vict. Masc. | Victimas de genero masculino |
| Vict. Fem. | Victimas de genero femenino |

### Funcionalidades de la tabla:
- **Ordenar:** Hacer clic en el encabezado de cualquier columna para ordenar ascendente/descendente.
- **Filtrar:** Escribir en el campo debajo de cada encabezado para buscar.
- **Paginacion:** 20 filas por pagina, con navegacion en la parte inferior.

---

## Botones de Exportacion

### Exportar HTML
Genera un archivo HTML con todos los graficos y KPIs tal como se ven en pantalla con los filtros seleccionados. El archivo se puede abrir en cualquier navegador (PC, celular, tablet) sin necesidad de tener el dashboard corriendo. Los graficos siguen siendo interactivos (zoom, hover). Ideal para compartir por mail o WhatsApp.

### Exportar Excel
Genera un archivo Excel (.xlsx) con los datos detallados filtrados. Incluye: provincia, ano, delito, categoria, hechos, tasas, victimas y desglose por genero.

---

## Conceptos clave

### Tasa vs Cantidad
- **Cantidad:** Numero absoluto. Buenos Aires siempre tendra mas delitos que Tierra del Fuego simplemente porque tiene mas poblacion.
- **Tasa:** Proporcion cada 100.000 habitantes. Permite comparar en igualdad de condiciones. Una tasa de 5 en Mendoza y 5 en CABA significa que ambas tienen la misma proporcion de delitos relativa a su poblacion.

### Promedio de tasas en rangos de anos
Cuando se seleccionan varios anos, las tasas se **promedian** (no se suman). Sumar tasas de distintos anos no tiene sentido estadistico porque cada ano tiene su propia poblacion de referencia. Las cantidades si se suman.

### Codigos padre y sub-codigos
Algunos delitos tienen desgloses mas recientes (ej: el codigo 11 se desglosa en 11_1, 11_2, etc.). El dashboard excluye automaticamente los sub-codigos cuando se muestran todos los delitos o una categoria completa, para evitar contar doble. Solo se muestran los sub-codigos cuando se selecciona un delito especifico que los contenga.

### Semaforo de colores
El sistema de colores sigue una logica de "semaforo criminal":
- **Verde:** Situacion favorable (por debajo del promedio, descenso del delito).
- **Amarillo:** Situacion intermedia (cercano al promedio, estable).
- **Rojo:** Situacion desfavorable (por encima del promedio, aumento del delito).

---

## Datos del SNIC

Los datos provienen del Sistema Nacional de Informacion Criminal (SNIC) del Ministerio de Seguridad de la Nacion. Incluyen 62 tipos de delitos agrupados en 11 categorias, con datos de las 24 jurisdicciones argentinas desde el ano 2000 hasta el 2024.
