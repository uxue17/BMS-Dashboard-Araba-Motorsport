# Constitución del Proyecto — BMS Dashboard (Araba Motorsport)

> Fase 1 de la metodología Specification-Driven Development (SDD).
> Este documento define los principios inmutables que guían cualquier decisión de diseño e implementación del repositorio.

## 1. Propósito

Construir una aplicación web local sencilla (**BMS Dashboard**) para visualizar tensiones de celdas y temperaturas de una batería eléctrica en el contexto del equipo universitario MotoStudent **Araba Motorsport** (departamento de Electrónica).

## 2. Principios fundamentales

1. **Simplicidad por encima de todo**
   - Nivel técnico básico-intermedio.
   - Se prefiere siempre la solución más directa, comprensible y mantenible frente a abstracciones complejas.
   - No se añaden dependencias externas fuera de las estrictamente necesarias (`streamlit`, `plotly`, `pandas`).

2. **Código legible y limpio**
   - Nombres descriptivos en español o convenciones claras y consistentes.
   - Funciones pequeñas con una única responsabilidad.
   - Sin duplicación de lógica entre módulos.
   - Comentarios breves y útiles para explicar el *porqué*, no lo obvio.

3. **Interfaz intuitiva y profesional**
   - Tema oscuro con estética de ingeniería electrónica y vehículos eléctricos (azul eléctrico como acento, verde para estado normal, naranja/rojo para advertencias/alertas).
   - Navegación clara mediante barra lateral y tarjetas limpias con bordes redondeados.
   - Sin sobrecargar la pantalla con controles o métricas innecesarias.

4. **Transparencia e identificación de los datos**
   - Los datos simulados deben identificarse **siempre** de forma visible como `DATOS SIMULADOS`.
   - Nunca se presentarán datos ficticios como mediciones reales de la moto ni se inventarán registros reales del equipo.

5. **Alcance estricto (sin *feature creep*)**
   - Solo se implementan las funcionalidades F1–F5 definidas en la especificación.
   - Queda explícitamente fuera de alcance:
     - Conexión física con el BMS (CAN, UART, SPI, Bluetooth, etc.).
     - Control de contactores, relés o cualquier función de seguridad eléctrica.
     - Bases de datos, autenticación, telemetría en tiempo real o históricos temporales complejos.
     - Exportación de informes, sistemas de notificaciones o simulaciones avanzadas de balanceo.

6. **Separación entre interfaz y gestión de datos**
   - `src/data.py`: carga, validación, generación de datos simulados, cálculo de métricas y evaluación de estados. Sin llamadas a Streamlit.
   - `src/components.py`: estilos CSS, tarjetas KPI, tablas visuales y gráficas Plotly.
   - `src/app.py`: punto de entrada, estado de sesión, barra lateral de navegación y ensamblaje de vistas.

## 3. Gobernanza

- Ninguna implementación comienza antes de aprobar los documentos SDD (`constitution.md`, `spec.md`, `plan.md`, `tasks.md`).
- Cualquier cambio de alcance o decisión técnica relevante debe reflejarse en `specs/001-bms-dashboard/spec.md` y `memory.md`.
- El repositorio debe mantenerse listo para compartirse en GitHub: sin credenciales, sin datos privados y sin archivos temporales.
