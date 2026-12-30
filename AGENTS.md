# AGENTS.md — Instrucciones para Agentes

Este archivo define las reglas permanentes para cualquier agente de desarrollo que trabaje en **BMS Dashboard – Araba Motorsport**.

## Contexto rápido

- Aplicación local sencilla en **Python + Streamlit + Plotly + Pandas + CSV** para visualizar tensiones de celdas y temperaturas de una batería eléctrica del equipo MotoStudent **Araba Motorsport** (Electrónica).
- Metodología: **Specification-Driven Development (SDD)**.

## Documentos de referencia (leer antes de editar)

1. `docs/constitution.md` — Principios inmutables del proyecto.
2. `specs/001-bms-dashboard/spec.md` — Requisitos funcionales, no funcionales y clarificaciones.
3. `specs/001-bms-dashboard/plan.md` — Arquitectura y diseño técnico.
4. `specs/001-bms-dashboard/tasks.md` — Tareas y progreso.
5. `memory.md` — Decisiones técnicas vigentes y estado actual.

## Reglas permanentes

- **Idioma:** Todo el contenido orientado al usuario (interfaz, mensajes de error, README, documentos SDD y comentarios útiles) debe estar en **español**.
- **Alcance estricto:** No añadir funcionalidades no solicitadas (sin conexión física al BMS, sin control de contactores, sin base de datos, sin login, sin streaming en tiempo real, sin exportación avanzada).
- **Separación de capas:**
  - `src/data.py` NO debe importar `streamlit` ni `plotly`.
  - `src/components.py` se encarga de estilos, tarjetas, tablas y gráficas Plotly.
  - `src/app.py` coordina estado de sesión, navegación lateral y vistas.
- **Dependencias mínimas:** Mantener solo `streamlit`, `pandas` y `plotly` en `requirements.txt` salvo justificación explícita.
- **Transparencia de datos:** Identificar siempre los datos ficticios como `DATOS SIMULADOS`. Nunca presentar datos simulados como mediciones reales del equipo ni subir datos privados/credenciales.
- **Seguridad y mantenimiento:** Validar siempre los CSV importados y mostrar errores claros en español sin romper la aplicación.
- **Sincronización:** Al tomar una decisión técnica relevante o completar tareas, actualizar `memory.md` y `specs/001-bms-dashboard/tasks.md`.

## Ejecución y verificación

```bash
pip install -r requirements.txt
streamlit run src/app.py
```

Después de cualquier cambio en `src/`, verificar sintaxis, lógica de `src/data.py` (datos simulados + CSV válidos/inválidos) y arranque correcto de Streamlit.
