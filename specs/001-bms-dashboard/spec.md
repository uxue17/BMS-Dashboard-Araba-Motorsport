# Especificación — 001 BMS Dashboard

> Fases 2 (Specification) y 3 (Clarification) de la metodología SDD.

## 1. Objetivo

Desarrollar **BMS Dashboard**, una aplicación local en Python con Streamlit que permita visualizar de manera rápida, clara y moderna las tensiones individuales de las celdas y las temperaturas de los sensores de una batería eléctrica a partir de datos simulados o un archivo CSV.

## 2. Usuarios objetivo

- Estudiantes e integrantes del departamento de Electrónica de **Araba Motorsport** (MotoStudent).
- Cualquier miembro del equipo que quiera ejecutar el proyecto localmente en su ordenador sin disponer de un BMS físico.

## 3. Funcionalidades (alcance cerrado)

| ID | Nombre | Descripción |
|----|--------|-------------|
| F1 | Panel principal | Tarjetas KPI con tensión total (V), tensión media de celdas (V), temperatura media (°C), número de celdas monitorizadas y estado general de las mediciones. |
| F2 | Monitorización de celdas | Tabla con el identificador de cada celda, su tensión medida (V) y un indicador visual de estado. |
| F3 | Monitorización de temperaturas | Tarjetas (o tabla) mostrando cada sensor de temperatura, su valor (°C) y su indicador visual de estado. |
| F4 | Gráficas | Dos gráficas interactivas Plotly con unidades claras: tensiones de las celdas (V) y temperaturas de los sensores (°C). |
| F5 | Gestión de datos | Dos opciones en la interfaz: cargar un archivo CSV y cargar datos simulados mediante un botón. |

## 4. Requisitos funcionales

- **RF-01 (Datos iniciales):** Al iniciar la aplicación sin datos cargados, debe mostrarse una pantalla de bienvenida clara con el botón para cargar datos simulados y la posibilidad de subir un archivo CSV.
- **RF-02 (Datos simulados):** El botón de datos simulados debe cargar un conjunto coherente de **12 celdas** (`C01`–`C12`, tensiones alrededor de `3,6 V`) y **4 sensores de temperatura** (`T01`–`T04`, temperaturas alrededor de `25 °C`), desde el archivo `data/example_data.csv` (o respaldo en código si el archivo no estuviera disponible).
- **RF-03 (Identificación de origen):** Mientras haya datos activos, la interfaz debe mostrar de forma visible si provienen de **Datos simulados** o de un **Archivo CSV** (incluyendo el nombre del archivo).
- **RF-04 (Importación CSV):** El usuario podrá subir un archivo `.csv` con columnas `tipo`, `id`, `valor`, `unidad`. El sistema validará:
  - Formato legible UTF-8 (o fallback común si aplica, manteniendo mensaje claro si falla).
  - Presencia de columnas obligatorias (`tipo`, `id`, `valor`, `unidad`).
  - Tipos válidos (`celda` o `temperatura`, insensible a mayúsculas y espacios).
  - Identificadores no vacíos y sin duplicados dentro del mismo tipo.
  - Valores numéricos finitos (sin NaN, sin infinitos, sin texto).
  - Al menos una celda y un sensor de temperatura.
- **RF-05 (Errores de CSV):** Ante un CSV inválido, la aplicación mostrará un mensaje de error claro en español explicando el problema, sin cerrar la aplicación ni corromper los datos válidos previos.
- **RF-06 (Cálculos del panel principal):**
  - `Tensión total (V)` = suma de las tensiones de todas las celdas.
  - `Tensión media (V)` = media aritmética de las tensiones de todas las celdas.
  - `Temperatura media (°C)` = media aritmética de todos los sensores de temperatura.
  - `Número de celdas` = conteo de registros de tipo `celda`.
  - `Estado general` = peor estado entre todas las celdas y todos los sensores (`Normal`, `Advertencia` o `Alerta`).
- **RF-07 (Visualización de celdas):** Tabla ordenada por `id` con columnas: `Celda`, `Tensión (V)` y `Estado` (indicador visual con color/texto).
- **RF-08 (Visualización de temperaturas):** Tarjetas organizadas en cuadrícula adaptable con `Sensor`, `Temperatura (°C)` e indicador visual de estado.
- **RF-09 (Gráficas interactivas):**
  - Gráfica de barras de tensiones por celda (eje X: ID de celda, eje Y: Tensión en `V`), coloreada según estado, con líneas de referencia sutiles o hover claro con unidades.
  - Gráfica de barras de temperaturas por sensor (eje X: ID de sensor, eje Y: Temperatura en `°C`), coloreada según estado, con hover claro con unidades.
- **RF-10 (Navegación lateral):** Barra lateral con selección de sección: `Panel principal`, `Celdas`, `Temperaturas` y `Gráficas`, además de los controles de carga de datos.

## 5. Requisitos no funcionales

- **RNF-01 (Usabilidad):** Interfaz moderna en tema oscuro, paleta coherente (fondo gris muy oscuro/negro, azul eléctrico principal, verde normal, naranja advertencia, rojo alerta), tarjetas redondeadas, tipografía limpia y buena legibilidad.
- **RNF-02 (Adaptabilidad):** Diseño adaptable al ancho de pantalla usando columnas fluidas de Streamlit, cuadrículas CSS y `width="stretch"` en gráficas y botones.
- **RNF-03 (Portabilidad):** Ejecutable en Windows, Linux y macOS con `streamlit run src/app.py` tras instalar `requirements.txt`.
- **RNF-04 (Rendimiento):** Carga de datos, validación y renderizado prácticamente instantáneos (< 1 s para archivos típicos de decenas o cientos de filas).
- **RNF-05 (Seguridad y privacidad):** Sin credenciales, sin red externa obligatoria en tiempo de ejecución y sin datos reales del equipo.

## 6. Criterios de aceptación

1. La aplicación arranca con `streamlit run src/app.py` sin errores ni excepciones en consola.
2. En el arranque se ofrece un botón visible para cargar datos simulados y un selector de archivo CSV.
3. Al cargar datos simulados se muestran 12 celdas (~3,6 V) y 4 sensores (~25 °C) con aviso visible de `DATOS SIMULADOS`.
4. Las 5 tarjetas del Panel principal coinciden exactamente con los cálculos manuales sobre los datos cargados.
5. La tabla de celdas muestra ID, tensión con formato `0.00 V` y estado visual.
6. La sección de temperaturas muestra cada sensor con formato `0.0 °C` y estado visual.
7. Las 2 gráficas interactivas muestran etiquetas de ejes, unidades (`V` y `°C`) y tooltips legibles.
8. Al importar un CSV válido con otro número de celdas/sensores (p. ej. 8 celdas y 3 sensores), todas las métricas, tablas y gráficas se actualizan correctamente.
9. Al importar un CSV inválido (columnas faltantes, archivo vacío, texto en `valor`, duplicados), se muestra un error claro y la app sigue operativa.
10. Se puede navegar por las 4 secciones sin errores en ningún estado (con datos o sin datos).

## 7. Casos de uso

- **CU-01 (Primera prueba sin BMS):** Un miembro del equipo clona el repositorio, instala dependencias, ejecuta Streamlit y pulsa `Cargar datos simulados`. Explora el Panel principal, la tabla de Celdas, las tarjetas de Temperaturas y las Gráficas.
- **CU-02 (Análisis de un CSV propio):** Un miembro de Electrónica sube un archivo `.csv` con mediciones de una prueba. El dashboard valida el formato, marca el origen como `Archivo CSV` y recalcula todas las vistas.
- **CU-03 (Error en archivo CSV):** El usuario sube por error un CSV incompleto o mal formateado. La aplicación indica exactamente qué falla sin bloquearse ni borrar la vista previa si existía.

---

## 8. Fase 3 — Clarificación y decisiones tomadas

Tras revisar la especificación, se identificaron las siguientes posibles ambigüedades y se resolvieron con la opción más sencilla:

| Ambigüedad detectada | Decisión tomada | Motivo |
|----------------------|-----------------|--------|
| **Formato exacto del CSV** (filas vs. columnas por celda) | Formato tabular largo: `tipo,id,valor,unidad` (p. ej. `celda,C01,3.62,V` y `temperatura,T01,24.5,°C`). | Permite cualquier número de celdas y sensores sin celdas vacías, es fácil de editar a mano y simplifica la validación con Pandas. |
| **Unidades en la columna `unidad`** (`C` vs. `°C`) | Se aceptan `C` y `°C` para temperatura (y `V` para celda), sin distinguir mayúsculas/minúsculas. El archivo de ejemplo usa `°C`. | Evita errores innecesarios si un usuario exporta un CSV sin el símbolo `°`. |
| **Separador decimal y delimitador CSV** | Delimitador coma (`,`) y punto decimal (`.`), estándar de Pandas/CSV internacional. | Estándar técnico sencillo y predecible. |
| **Estado inicial al abrir la app** | Mostrar una vista limpia de bienvenida con botón destacado `Cargar datos simulados` y opción de subir CSV (también accesibles siempre desde la barra lateral). | Cumple literalmente "al iniciar la aplicación debe haber una opción para cargar datos de ejemplo" y evita confusión con números antes de que el usuario elija un origen. |
| **Umbrales de estado visual (referencia básica Li-ion)** | **Tensión celda:** Normal `3.30–4.10 V`; Advertencia `3.00–3.29 V` o `4.11–4.20 V`; Alerta `< 3.00 V` o `> 4.20 V`. **Temperatura:** Normal `10.0–40.0 °C`; Advertencia `0.0–9.9 °C` o `40.1–50.0 °C`; Alerta `< 0.0 °C` o `> 50.0 °C`. | Umbrales orientativos razonables solo para visualización educativa (no representan límites oficiales ni lógica de seguridad del acumulador real). Se muestran claramente como referencia visual. |
| **Presentación de temperaturas (tarjetas vs. tabla)** | Tarjetas en cuadrícula para F3 (diferenciándose visualmente de la tabla de celdas en F2). | Aporta variedad visual clara y cumple con "tarjetas o una tabla". |
| **Navegación de F4 (gráficas)** | Sección dedicada `Gráficas` en la barra lateral con las dos gráficas interactivas apiladas o lado a lado según el ancho. | Mantiene cada sección limpia y sin saturación visual. |
| **Origen de los datos simulados** | Leer `data/example_data.csv` desde disco para que exista una única fuente de verdad coherente entre ejemplo CSV y botón simulado. | Evita duplicar datos entre código y archivo, y permite inspeccionar fácilmente los datos de ejemplo. |
