# Memoria del Proyecto — BMS Dashboard

## 1. Descripción del proyecto

**BMS Dashboard** es una aplicación local sencilla desarrollada para el departamento de Electrónica del equipo universitario MotoStudent **Araba Motorsport**. Permite visualizar tensiones individuales de celdas y temperaturas de sensores de una batería eléctrica a partir de datos simulados o archivos CSV.

## 2. Objetivos

- Ofrecer una interfaz moderna, oscura, clara e intuitiva orientada a ingeniería electrónica y vehículos eléctricos.
- Permitir probar la herramienta sin BMS físico mediante datos simulados claramente identificados.
- Permitir importar archivos CSV propios con validación clara de errores.
- Mantener el proyecto sencillo, legible y fácil de descargar y ejecutar por cualquier miembro del equipo.

## 3. Tecnologías

- **Lenguaje:** Python
- **Interfaz:** Streamlit
- **Gráficas:** Plotly
- **Datos:** Pandas
- **Formato de entrada:** CSV (UTF-8)

## 4. Decisiones técnicas

- **Metodología SDD:** Se redactaron y revisaron `constitution.md`, `spec.md`, `plan.md` y `tasks.md` antes de escribir código.
- **Formato CSV elegido:** `tipo,id,valor,unidad` (p. ej. `celda,C01,3.62,V` y `temperatura,T01,24.5,°C`). Permite cualquier número de celdas y sensores sin columnas vacías ni NaN. Se aceptan `C` y `°C` como unidad de temperatura.
- **Fuente única de datos simulados:** El botón `Cargar datos simulados` lee `data/example_data.csv` (12 celdas alrededor de 3,6 V y 4 sensores alrededor de 25 °C).
- **Estado inicial:** Pantalla de bienvenida limpia con botón para cargar datos simulados y opción de subir CSV (ambos también siempre visibles en la barra lateral).
- **Umbrales de estado (orientativos):**
  - Celdas (V): Normal `3.30–4.10`, Advertencia `3.00–3.29` o `4.11–4.20`, Alerta `< 3.00` o `> 4.20`.
  - Temperaturas (°C): Normal `10.0–40.0`, Advertencia `0.0–9.9` o `40.1–50.0`, Alerta `< 0.0` o `> 50.0`.
- **Tema nativo oscuro:** Se añade `.streamlit/config.toml` para que los controles nativos de Streamlit coincidan con la paleta oscura y azul eléctrico (`#00B4FF`).
- **Sin acoplamiento:** `src/data.py` es independiente de Streamlit/Plotly.
- **Compatibilidad Streamlit 1.50+:** Se reemplazó `use_container_width=True` por `width="stretch"` en `st.button` y `st.plotly_chart` tras detectar un aviso de obsolescencia en Streamlit 1.69, actualizando `requirements.txt` a `streamlit>=1.50,<2.0`.
- **Reinicio de token de subida CSV:** Al quitar el archivo del `file_uploader`, se limpia `last_upload_token` en `st.session_state` para permitir volver a subir el mismo archivo más tarde.

## 5. Estructura del proyecto

- `AGENTS.md`: instrucciones permanentes para agentes.
- `memory.md`: memoria viva del proyecto.
- `README.md`: guía de instalación, ejecución y formato CSV en español.
- `requirements.txt`: dependencias mínimas (`streamlit`, `pandas`, `plotly`).
- `.gitignore`: exclusiones para Python/Streamlit.
- `.streamlit/config.toml`: configuración de tema oscuro nativo.
- `docs/constitution.md`: principios SDD.
- `specs/001-bms-dashboard/`: `spec.md`, `plan.md`, `tasks.md`.
- `data/example_data.csv`: datos simulados de ejemplo (12 celdas, 4 sensores).
- `src/data.py`: carga, validación CSV, cálculo de métricas y evaluación de estados.
- `src/components.py`: estilos CSS, tarjetas, tabla de celdas y gráficas Plotly.
- `src/app.py`: punto de entrada Streamlit, barra lateral y navegación entre secciones.

## 6. Funcionalidades implementadas

- **F1. Panel principal:** 5 tarjetas KPI (tensión total, tensión media, temperatura media, celdas monitorizadas y estado general) con umbrales orientativos y aviso visible para datos simulados.
- **F2. Monitorización de celdas:** tabla oscura ordenada naturalmente con identificador, tensión (`V`) y badge visual de estado (`Normal`, `Advertencia`, `Alerta`).
- **F3. Monitorización de temperaturas:** cuadrícula adaptable de tarjetas por sensor (`°C`) con badge visual de estado.
- **F4. Gráficas:** dos gráficas interactivas Plotly (tensiones por celda en `V` y temperaturas por sensor en `°C`), línea de media y tooltips claros.
- **F5. Datos:** botón `Cargar datos simulados` (en pantalla inicial y barra lateral) e importación de archivos `.csv` con validación en español y protección de datos previos ante errores.

## 7. Limitaciones actuales

- No existe conexión física con el BMS (CAN, UART, etc.).
- No incluye control de contactores ni funciones de seguridad eléctrica.
- Los datos incluidos son exclusivamente simulados (no son mediciones reales de la moto).
- No gestiona series temporales históricas, autenticación ni base de datos.

## 8. Estado del desarrollo

- **Fase actual:** Validación completada (Fases 1–7 SDD). Aplicación lista para uso local y publicación en GitHub.
- **Verificación ejecutada:**
  - Compilación sintáctica de `src/data.py`, `src/components.py` y `src/app.py`.
  - Pruebas de `src/data.py`: datos simulados (`43.26 V` total, `3.60 V` media mostrada, `25.0 °C` media, estado `Normal`), CSV válido personalizado (orden natural, unidad `C`/`°C`, estados `Advertencia`/`Alerta`) y 14 casos inválidos rechazados con mensajes en español.
  - Pruebas de gráficas Plotly (`V` y `°C`).
  - Pruebas `AppTest` de Streamlit sobre pantalla inicial, carga de datos simulados y navegación por las 4 secciones sin errores ni avisos de obsolescencia.
  - Arranque real de Streamlit en modo headless con respuesta HTTP `200: ok` en `/_stcore/health`.
- **Entorno local actual:** Python 3.12.10 oficial independiente (instalado vía `winget` en `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`), sustituyendo el `.venv` anterior basado en KiCad 10.0 (Python 3.11.5). Paquetes instalados en `.venv/`: `streamlit 1.69.0`, `pandas 2.3.3`, `plotly 6.9.0`.
- **Resolución de ejecución local:** `python` en el `PATH` previo apuntaba al alias de Microsoft Store (`WindowsApps\python.exe`) y `.venv` dependía de KiCad 10.0. Al reconstruir `.venv` con Python 3.12.10 independiente, `python`, `streamlit`, las pruebas y el servidor local en `http://localhost:8501` funcionan correctamente (`200 ok`).
- **Última actualización:** 2026-12-30.
