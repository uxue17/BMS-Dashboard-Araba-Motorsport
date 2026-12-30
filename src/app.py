"""Punto de entrada de BMS Dashboard (Araba Motorsport — Electrónica)."""

from __future__ import annotations

import streamlit as st

from components import (
    build_temperature_chart,
    build_voltage_chart,
    inject_custom_styles,
    render_cells_table,
    render_empty_state,
    render_header,
    render_kpi_cards,
    render_sidebar_brand,
    render_temperature_cards,
)
from data import (
    BatteryDataset,
    DataValidationError,
    TEMP_NORMAL_MAX,
    TEMP_NORMAL_MIN,
    VOLTAGE_NORMAL_MAX,
    VOLTAGE_NORMAL_MIN,
    compute_summary,
    load_simulated_data,
    parse_bms_csv,
)

SECTIONS = (
    "Panel principal",
    "Celdas",
    "Temperaturas",
    "Gráficas",
)

SECTION_SUBTITLES = {
    "Panel principal": "Resumen general de la batería monitorizada",
    "Celdas": "Tensiones individuales e indicador de estado por celda",
    "Temperaturas": "Lecturas actuales de los sensores de temperatura",
    "Gráficas": "Visualización interactiva de tensiones y temperaturas",
}


def _load_simulated_into_session() -> None:
    """Carga el conjunto de datos simulados en el estado de sesión."""
    try:
        st.session_state["dataset"] = load_simulated_data()
        st.session_state["data_error"] = None
    except DataValidationError as exc:
        st.session_state["data_error"] = f"Error al cargar datos simulados: {exc}"


def _handle_uploaded_csv(uploaded_file) -> None:
    """Procesa un archivo CSV subido una sola vez por archivo distinto."""
    if uploaded_file is None:
        st.session_state["last_upload_token"] = None
        return

    file_bytes = uploaded_file.getvalue()
    upload_token = (uploaded_file.name, len(file_bytes), hash(file_bytes))
    if st.session_state.get("last_upload_token") == upload_token:
        return

    st.session_state["last_upload_token"] = upload_token
    try:
        st.session_state["dataset"] = parse_bms_csv(
            raw_source=file_bytes,
            source_type="csv",
            source_label=uploaded_file.name,
        )
        st.session_state["data_error"] = None
    except DataValidationError as exc:
        st.session_state["data_error"] = str(exc)


def _render_sidebar() -> str:
    """Dibuja la barra lateral de navegación y gestión de datos (F5)."""
    with st.sidebar:
        render_sidebar_brand()

        section = st.radio(
            "Navegación",
            options=SECTIONS,
            index=0,
        )

        st.divider()
        st.markdown("**Datos**")

        if st.button("⚡ Cargar datos simulados", width="stretch"):
            _load_simulated_into_session()

        uploaded_file = st.file_uploader(
            "Cargar archivo CSV",
            type=["csv"],
            help="Columnas esperadas: tipo,id,valor,unidad",
        )
        _handle_uploaded_csv(uploaded_file)

        dataset: BatteryDataset | None = st.session_state.get("dataset")
        if dataset is None:
            st.caption("Estado de datos: sin cargar.")
        elif dataset.source_type == "simulado":
            st.caption("Origen activo: **Datos simulados** (ejemplo).")
        else:
            st.caption(f"Origen activo: **CSV** (`{dataset.source_label}`).")

        st.divider()
        st.caption(
            "Herramienta educativa de visualización. No se conecta al BMS físico "
            "ni controla sistemas de seguridad."
        )

    return section


def main() -> None:
    """Inicializa y renderiza la aplicación BMS Dashboard."""
    st.set_page_config(
        page_title="BMS Dashboard · Araba Motorsport",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.session_state.setdefault("dataset", None)
    st.session_state.setdefault("data_error", None)
    st.session_state.setdefault("last_upload_token", None)

    inject_custom_styles()
    section = _render_sidebar()

    data_error: str | None = st.session_state.get("data_error")
    if data_error:
        st.error(data_error)

    dataset: BatteryDataset | None = st.session_state.get("dataset")
    render_header(
        title=section,
        subtitle=SECTION_SUBTITLES[section],
        dataset=dataset,
    )

    if dataset is None:
        if render_empty_state():
            _load_simulated_into_session()
            st.rerun()
        return

    if section == "Panel principal":
        summary = compute_summary(dataset)
        render_kpi_cards(summary)
    elif section == "Celdas":
        render_cells_table(dataset.cells_df)
        st.caption(
            f"Mostrando {len(dataset.cells_df)} celdas. "
            f"Rango normal orientativo: {VOLTAGE_NORMAL_MIN:.2f} V – {VOLTAGE_NORMAL_MAX:.2f} V."
        )
    elif section == "Temperaturas":
        render_temperature_cards(dataset.temps_df)
        st.caption(
            f"Mostrando {len(dataset.temps_df)} sensores. "
            f"Rango normal orientativo: {TEMP_NORMAL_MIN:.1f} °C – {TEMP_NORMAL_MAX:.1f} °C."
        )
    elif section == "Gráficas":
        chart_config = {"displaylogo": False}
        voltage_fig = build_voltage_chart(dataset.cells_df)
        temp_fig = build_temperature_chart(dataset.temps_df)

        st.plotly_chart(voltage_fig, width="stretch", config=chart_config)
        st.plotly_chart(temp_fig, width="stretch", config=chart_config)
        st.caption(
            "Gráficas interactivas con Plotly: pasa el cursor sobre cada barra para ver "
            "el valor exacto y su estado."
        )


if __name__ == "__main__":
    main()
