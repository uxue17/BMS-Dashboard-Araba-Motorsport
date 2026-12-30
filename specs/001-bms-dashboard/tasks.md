# Tareas — 001 BMS Dashboard

> Fase 5 de la metodología SDD. Lista ordenada de tareas pequeñas y verificables.

## Fase 1–5: Documentación y preparación SDD

- [x] **T01.** Crear `docs/constitution.md` con los principios del proyecto.
- [x] **T02.** Crear `specs/001-bms-dashboard/spec.md` (especificación y fase de clarificación).
- [x] **T03.** Crear `specs/001-bms-dashboard/plan.md` con arquitectura, módulos y plan de validación.
- [x] **T04.** Crear `specs/001-bms-dashboard/tasks.md` (este archivo).
- [x] **T05.** Crear `AGENTS.md` con instrucciones permanentes para agentes.
- [x] **T06.** Crear `memory.md` con el estado inicial y decisiones técnicas.

## Fase 6: Implementación

- [x] **T07.** Crear `data/example_data.csv` con 12 celdas (~3,6 V) y 4 sensores (~25 °C) en formato `tipo,id,valor,unidad`.
- [x] **T08.** Crear `.streamlit/config.toml` con tema oscuro base y azul eléctrico.
- [x] **T09.** Implementar `src/data.py` (constantes de estado, validación CSV, carga de simulados y cálculo de métricas).
- [x] **T10.** Implementar `src/components.py` (CSS oscuro, tarjetas KPI, tabla de celdas, tarjetas de temperaturas y gráficas Plotly).
- [x] **T11.** Implementar `src/app.py` (configuración Streamlit, estado de sesión, barra lateral y vistas F1–F5).
- [x] **T12.** Crear `requirements.txt` con las dependencias mínimas (`streamlit`, `pandas`, `plotly`).
- [x] **T13.** Crear `.gitignore` adecuado para proyectos Python/Streamlit.
- [x] **T14.** Redactar `README.md` en español con explicación, instalación, ejecución, uso y formato CSV.

## Fase 7: Validación y cierre

- [x] **T15.** Ejecutar pruebas automatizadas sobre `src/data.py` (cálculos, estados, CSV válidos e inválidos).
- [x] **T16.** Verificar generación de figuras Plotly y ausencia de errores de sintaxis/importación en `src/`.
- [x] **T17.** Arrancar la aplicación Streamlit y comprobar que inicia sin errores y responde correctamente.
- [x] **T18.** Revisar y corregir cualquier fallo encontrado durante las pruebas.
- [x] **T19.** Actualizar `memory.md` y marcar tareas completadas en `tasks.md`.
