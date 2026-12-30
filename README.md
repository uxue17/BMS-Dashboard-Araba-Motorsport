# BMS Dashboard — Araba Motorsport

Aplicación local sencilla para monitorizar de forma visual las tensiones de las celdas y las temperaturas de una batería eléctrica, desarrollada para el departamento de Electrónica del equipo universitario de MotoStudent **Araba Motorsport**.

> **Nota importante:** Los datos incluidos en el repositorio son **simulados** (ficticios) para probar la aplicación sin disponer de un BMS físico. No representan mediciones reales de la moto ni incluyen funciones de seguridad o control del acumulador.

## ¿Qué es y para qué sirve?

**BMS Dashboard** permite abrir, revisar y presentar de forma clara y moderna los datos básicos de una batería eléctrica desde el ordenador:

- **Panel principal (F1):** tensión total (V), tensión media de las celdas (V), temperatura media (°C), número de celdas monitorizadas y estado general.
- **Celdas (F2):** tabla con el identificador, la tensión medida (V) y el indicador visual de estado de cada celda.
- **Temperaturas (F3):** tarjetas con la lectura (°C) y el estado de cada sensor de temperatura.
- **Gráficas (F4):** dos gráficas interactivas de tensiones por celda (V) y temperaturas por sensor (°C).
- **Datos (F5):** botón para cargar datos simulados y selector para importar archivos CSV propios con validación de errores.

## Tecnologías utilizadas

- **Python** — lenguaje principal
- **Streamlit** — interfaz gráfica web local
- **Plotly** — gráficas interactivas
- **Pandas** — lectura, validación y cálculo de datos
- **CSV** — formato sencillo para importar mediciones

## Instalación

1. Clona o descarga este repositorio:

```bash
git clone <url-del-repositorio>
cd BMS-Dashboard
```

2. (Recomendado) Crea y activa un entorno virtual:

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Instala las dependencias:

```bash
pip install -r requirements.txt
```

## Ejecución

Desde la carpeta raíz del proyecto (`BMS-Dashboard`), ejecuta:

```bash
streamlit run src/app.py
```

Se abrirá automáticamente en tu navegador (normalmente en `http://localhost:8501`).

## Link directo

https://bms-dashboard-araba-motorsport.streamlit.app

## Cómo cargar datos

Al iniciar la aplicación tienes dos opciones:

1. **Datos simulados:** pulsa el botón **Cargar datos simulados** (en la pantalla principal o en la barra lateral). Se cargará `data/example_data.csv` con 12 celdas (~3,6 V) y 4 sensores de temperatura (~25 °C), claramente marcados como `DATOS SIMULADOS`.
2. **Archivo CSV propio:** utiliza el selector **Cargar archivo CSV** de la barra lateral para importar tus mediciones. Si el archivo tiene algún error de formato, se mostrará un mensaje claro en español sin cerrar la aplicación ni borrar los datos válidos anteriores.

## Formato del archivo CSV

El CSV debe estar codificado en UTF-8, separado por comas (`,`), usar punto decimal (`.`) y contener estas 4 columnas obligatorias:

| Columna | Descripción | Valores válidos |
|---------|-------------|-----------------|
| `tipo` | Tipo de medición | `celda` o `temperatura` |
| `id` | Identificador único dentro de su tipo | Ejemplo: `C01`, `C02`, `T01`, `T02` |
| `valor` | Medición numérica finita | Ejemplo: `3.61`, `24.4` |
| `unidad` | Unidad de medida | `V` para celdas; `°C` o `C` para temperatura |

El archivo debe contener al menos **una celda** y **un sensor de temperatura**, sin identificadores duplicados dentro del mismo tipo.

Ejemplo (`data/example_data.csv`):

```csv
tipo,id,valor,unidad
celda,C01,3.61,V
celda,C02,3.59,V
temperatura,T01,24.4,°C
temperatura,T02,25.1,°C
```

## Umbrales de estado (orientativos)

Para facilitar la lectura visual se aplican rangos orientativos educativos (no sustituyen especificaciones reales de fabricante ni lógica de seguridad):

| Medición | Normal (verde) | Advertencia (naranja) | Alerta (rojo) |
|----------|----------------|-----------------------|---------------|
| Tensión de celda | `3.30 V` – `4.10 V` | `3.00 V` – `3.29 V` o `4.11 V` – `4.20 V` | `< 3.00 V` o `> 4.20 V` |
| Temperatura | `10.0 °C` – `40.0 °C` | `0.0 °C` – `9.9 °C` o `40.1 °C` – `50.0 °C` | `< 0.0 °C` o `> 50.0 °C` |

## Estructura del proyecto

```text
BMS-Dashboard/
├── .gitignore
├── .streamlit/
│   └── config.toml
├── AGENTS.md
├── memory.md
├── README.md
├── requirements.txt
├── data/
│   └── example_data.csv
├── docs/
│   └── constitution.md
├── specs/
│   └── 001-bms-dashboard/
│       ├── spec.md
│       ├── plan.md
│       └── tasks.md
└── src/
    ├── app.py
    ├── data.py
    └── components.py
```

## Metodología SDD

El desarrollo sigue **Specification-Driven Development (SDD)**:

1. `docs/constitution.md` — principios del proyecto
2. `specs/001-bms-dashboard/spec.md` — especificación y clarificaciones
3. `specs/001-bms-dashboard/plan.md` — arquitectura y diseño técnico
4. `specs/001-bms-dashboard/tasks.md` — tareas ordenadas y seguimiento

## Limitaciones actuales

- No se conecta a un BMS físico (sin CAN, UART, etc.).
- No controla contactores, relés ni protecciones eléctricas.
- No incluye históricos temporales, base de datos ni autenticación.
