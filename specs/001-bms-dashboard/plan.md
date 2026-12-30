# Plan Técnico — 001 BMS Dashboard

> Fase 4 de la metodología SDD.

## 1. Arquitectura

La aplicación sigue una arquitectura sencilla de tres capas en un solo paquete `src/`, separando claramente datos y presentación:

```text
  data/example_data.csv  ──┐
                           ├──►  src/data.py  (carga, validación, métricas, estados)
  CSV subido por usuario ──┘           │
                                       ▼
                                src/app.py  (estado de sesión, barra lateral, navegación)
                                       │
                                       ▼
                             src/components.py  (CSS tema oscuro, tarjetas KPI, tablas, Plotly)
```

- **Flujo de datos unidireccional:** `app.py` obtiene un objeto `BatteryDataset` (DataFrame de celdas, DataFrame de temperaturas, origen y nombre) desde `data.py`, calcula el resumen `BatterySummary` y delega el pintado a `components.py`.
- **Sin acoplamiento:** `data.py` no importa Streamlit ni Plotly, lo que facilita probarlo directamente desde Python.

## 2. Tecnologías

| Tecnología | Uso |
|------------|-----|
| Python 3.10+ | Lenguaje principal |
| Streamlit | Interfaz web local, barra lateral, carga de archivos y gestión de sesión |
| Pandas | Lectura, limpieza, validación y agregación de datos tabulares |
| Plotly | Gráficas interactivas de barras con hover y estilo oscuro |
| CSV (UTF-8) | Formato de entrada sencillo para datos de ejemplo y archivos externos |

No se añade ningún paquete adicional (sin frameworks de testing obligatorios para no añadir dependencias; las validaciones automatizadas se pueden ejecutar con `unittest`/`python`).

## 3. Estructura del proyecto

```text
BMS-Dashboard/
├── .gitignore
├── .streamlit/
│   └── config.toml          # Tema oscuro nativo de Streamlit (justificación: evita parpadeo blanco y alinea controles)
├── AGENTS.md                # Instrucciones permanentes para agentes
├── memory.md                # Contexto vivo y estado del proyecto
├── README.md                # Documentación de uso en español
├── requirements.txt         # Dependencias mínimas (streamlit, pandas, plotly)
├── data/
│   └── example_data.csv     # Datos simulados coherentes (12 celdas, 4 sensores)
├── docs/
│   └── constitution.md      # Principios SDD del proyecto
├── specs/
│   └── 001-bms-dashboard/
│       ├── spec.md          # Especificación y clarificaciones
│       ├── plan.md          # Este plan técnico
│       └── tasks.md         # Lista ordenada de tareas
└── src/
    ├── __init__.py          # (Opcional: no necesario si se añade src al path; se evita archivo extra)
    ├── app.py               # Entrada principal Streamlit y vistas F1–F5
    ├── data.py              # Carga CSV, datos simulados, validación, cálculos y estados
    └── components.py        # Estilos CSS, tarjetas KPI, tabla celdas, tarjetas temp, gráficas Plotly
```

> **Nota sobre `.streamlit/config.toml`:** Es la única adición mínima respecto al árbol base del enunciado y está justificada técnicamente para que los widgets nativos de Streamlit (barra lateral, `file_uploader`, botones, `dataframe`) adopten el tema oscuro y el azul eléctrico `#00B4FF` de forma nativa.

## 4. Diseño de módulos

### 4.1 `data/example_data.csv`
- 16 filas de datos más cabecera `tipo,id,valor,unidad`.
- 12 celdas (`C01`–`C12`): valores coherentes alrededor de `3.60 V` (`3.55` a `3.66 V`).
- 4 sensores de temperatura (`T01`–`T04`): valores coherentes alrededor de `25.0 °C` (`24.1` a `26.2 °C`).

### 4.2 `src/data.py`
- Constantes de umbrales orientativos de estado (`VOLTAGE_NORMAL_MIN`, `VOLTAGE_NORMAL_MAX`, `VOLTAGE_WARN_MIN`, `VOLTAGE_WARN_MAX`, `TEMP_NORMAL_MIN`, `TEMP_NORMAL_MAX`, `TEMP_WARN_MIN`, `TEMP_WARN_MAX`).
- `dataclass BatteryDataset`: `cells_df`, `temps_df`, `source_type` (`"simulado"` | `"csv"`), `source_label`.
- `dataclass BatterySummary`: `total_voltage`, `avg_voltage`, `avg_temperature`, `cell_count`, `sensor_count`, `overall_status`.
- `DataValidationError(ValueError)`: excepción específica con mensaje claro en español.
- Funciones principales:
  - `evaluate_voltage_status(voltage: float) -> str` (`"Normal"`, `"Advertencia"`, `"Alerta"`).
  - `evaluate_temperature_status(temp: float) -> str`.
  - `evaluate_overall_status(statuses: list[str]) -> str`.
  - `parse_bms_csv(raw_source, source_type: str, source_label: str) -> BatteryDataset`.
  - `load_simulated_data() -> BatteryDataset` (lee `data/example_data.csv` usando ruta relativa al proyecto).
  - `compute_summary(dataset: BatteryDataset) -> BatterySummary`.

### 4.3 `src/components.py`
- Paleta centralizada en constantes (`BG_DARK`, `CARD_BG`, `BORDER_COLOR`, `ACCENT_BLUE`, `STATUS_COLORS`).
- `inject_custom_styles()`: CSS ligero para fondo, tarjetas redondeadas, encabezados limpios, badges de origen (`DATOS SIMULADOS` / `ARCHIVO CSV`) y etiquetas de estado.
- `render_header(title, subtitle, dataset)`: encabezado de sección con badge visible de origen de datos.
- `render_empty_state() -> bool`: pantalla de bienvenida cuando aún no hay datos cargados, con botón principal `Cargar datos simulados`.
- `render_kpi_cards(summary)`: las 5 tarjetas de F1 con iconos sencillos y formato numérico claro.
- `render_cells_table(cells_df)`: tabla de F2 con identificador, tensión formateada (`V`) e indicador visual de estado (badge colorido en tabla HTML limpia o dataframe estilizado; una tabla HTML limpia con tema oscuro garantiza colores consistentes y bordes redondeados sin recargar).
- `render_temperature_cards(temps_df)`: cuadrícula de tarjetas para F3 con sensor, valor (`°C`) e indicador visual de estado.
- `build_voltage_chart(cells_df) -> go.Figure` y `build_temperature_chart(temps_df) -> go.Figure`: gráficas Plotly interactivas con barras redondeadas/limpias, colores por estado (o azul eléctrico para normales para reforzar la identidad visual: usaremos azul eléctrico `#00B4FF` para barras normales o verde? Mejor: **azul eléctrico `#00B4FF`** como color principal de barras normales en la gráfica de tensión y temperatura, **naranja `#F59E0B`** en advertencia y **rojo `#EF4444`** en alerta, y una pequeña leyenda/color de estado en los indicadores. Así se lucen el azul eléctrico y el tema oscuro, y las advertencias/alertas saltan a la vista al instante).

### 4.4 `src/app.py`
- `st.set_page_config(page_title="BMS Dashboard · Araba Motorsport", page_icon="⚡", layout="wide")`.
- Gestión de `st.session_state["dataset"]` y `st.session_state["last_upload_token"]` (para evitar re-procesar el mismo archivo subido en cada rerun y permitir alternar libremente entre CSV y botón `Cargar datos simulados`).
- Barra lateral (`st.sidebar`):
  - Identidad del proyecto (`BMS Dashboard` / `Araba Motorsport · Electrónica`).
  - Selector de sección (`st.radio`): `Panel principal`, `Celdas`, `Temperaturas`, `Gráficas`.
  - Bloque `Datos`: botón `Cargar datos simulados`, `st.file_uploader` (solo `.csv`), indicador breve del origen actual.
  - Nota al pie discreta indicando que los umbrales son orientativos y la herramienta es solo de visualización.
- Renderizado condicional según sección elegida y si existe `dataset`.

## 5. Estrategia de validación (Fase 7)

1. Comprobar que `src/data.py` carga `data/example_data.csv` y devuelve 12 celdas, 4 sensores y cálculos exactos.
2. Probar `parse_bms_csv` con casos válidos (distinto número de celdas/sensores, unidad `C` y `°C`, mayúsculas) y casos inválidos (archivo vacío, columnas faltantes, `tipo` desconocido, `valor` no numérico, IDs duplicados, falta de celdas o sensores, NaN/inf).
3. Comprobar que `build_voltage_chart` y `build_temperature_chart` generan figuras Plotly válidas con títulos, ejes y unidades (`V` y `°C`).
4. Comprobar sintaxis e importaciones de `src/app.py`, `src/components.py` y `src/data.py`.
5. Arrancar `streamlit run src/app.py` en modo headless y verificar que el servidor responde correctamente (HTTP 200) y no emite excepciones.
6. Corregir cualquier problema detectado y actualizar `tasks.md` y `memory.md`.
