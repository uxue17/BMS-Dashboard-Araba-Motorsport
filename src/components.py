"""Componentes visuales y gráficas interactivas para BMS Dashboard."""

from __future__ import annotations

import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data import (
    BatteryDataset,
    BatterySummary,
    STATUS_ALERT,
    STATUS_NORMAL,
    STATUS_WARNING,
    TEMP_NORMAL_MAX,
    TEMP_NORMAL_MIN,
    VOLTAGE_NORMAL_MAX,
    VOLTAGE_NORMAL_MIN,
)

# Paleta visual de ingeniería electrónica / vehículo eléctrico
BG_DARK = "#0B0F14"
CARD_BG = "#111827"
CARD_BORDER = "#1F2937"
ACCENT_BLUE = "#00B4FF"
TEXT_PRIMARY = "#F1F5F9"
TEXT_MUTED = "#94A3B8"

STATUS_COLORS = {
    STATUS_NORMAL: "#22C55E",
    STATUS_WARNING: "#F59E0B",
    STATUS_ALERT: "#EF4444",
}

STATUS_ICONS = {
    STATUS_NORMAL: "●",
    STATUS_WARNING: "▲",
    STATUS_ALERT: "■",
}

# Colores de barras en gráficas (azul eléctrico para valores normales)
CHART_BAR_COLORS = {
    STATUS_NORMAL: ACCENT_BLUE,
    STATUS_WARNING: "#F59E0B",
    STATUS_ALERT: "#EF4444",
}


def inject_custom_styles() -> None:
    """Inyecta estilos CSS oscuros minimalistas y responsivos."""
    st.markdown(
        f"""
        <style>
            .stApp {{
                background: radial-gradient(circle at top right, rgba(0, 180, 255, 0.08), transparent 40%),
                            {BG_DARK};
                color: {TEXT_PRIMARY};
            }}

            .block-container {{
                padding-top: 2rem;
                padding-bottom: 2.5rem;
                max-width: 1200px;
            }}

            section[data-testid="stSidebar"] {{
                background-color: #0D131C;
                border-right: 1px solid {CARD_BORDER};
            }}

            .bms-header {{
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                justify-content: space-between;
                gap: 0.75rem;
                margin-bottom: 1.25rem;
            }}

            .bms-title {{
                margin: 0;
                font-size: 1.9rem;
                font-weight: 700;
                letter-spacing: -0.02em;
                color: {TEXT_PRIMARY};
            }}

            .bms-subtitle {{
                margin: 0.2rem 0 0 0;
                font-size: 0.95rem;
                color: {TEXT_MUTED};
            }}

            .bms-source-badge {{
                display: inline-flex;
                align-items: center;
                gap: 0.45rem;
                padding: 0.38rem 0.85rem;
                border-radius: 999px;
                font-size: 0.78rem;
                font-weight: 600;
                letter-spacing: 0.04em;
                text-transform: uppercase;
            }}

            .bms-source-sim {{
                background: rgba(245, 158, 11, 0.14);
                color: #FCD34D;
                border: 1px solid rgba(245, 158, 11, 0.42);
            }}

            .bms-source-csv {{
                background: rgba(0, 180, 255, 0.14);
                color: #7DD3FC;
                border: 1px solid rgba(0, 180, 255, 0.42);
            }}

            .bms-sim-banner {{
                background: rgba(245, 158, 11, 0.09);
                border: 1px solid rgba(245, 158, 11, 0.32);
                border-left: 4px solid #F59E0B;
                border-radius: 10px;
                padding: 0.65rem 1rem;
                margin-bottom: 1.25rem;
                font-size: 0.88rem;
                color: #FDE68A;
            }}

            .bms-kpi-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(155px, 1fr));
                gap: 0.9rem;
                margin-bottom: 1.25rem;
            }}

            .bms-card {{
                background: {CARD_BG};
                border: 1px solid {CARD_BORDER};
                border-top: 3px solid {ACCENT_BLUE};
                border-radius: 14px;
                padding: 1.15rem 1.25rem;
                transition: transform 0.15s ease, border-color 0.15s ease;
            }}

            .bms-card:hover {{
                transform: translateY(-2px);
                border-color: rgba(0, 180, 255, 0.45);
            }}

            .bms-card-label {{
                font-size: 0.8rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                color: {TEXT_MUTED};
                margin-bottom: 0.55rem;
            }}

            .bms-card-value {{
                font-size: 1.85rem;
                font-weight: 700;
                color: {TEXT_PRIMARY};
                font-variant-numeric: tabular-nums;
                line-height: 1.15;
            }}

            .bms-card-unit {{
                font-size: 1rem;
                font-weight: 500;
                color: {ACCENT_BLUE};
                margin-left: 0.25rem;
            }}

            .bms-card-note {{
                margin-top: 0.45rem;
                font-size: 0.8rem;
                color: {TEXT_MUTED};
            }}

            .bms-info-box {{
                background: {CARD_BG};
                border: 1px solid {CARD_BORDER};
                border-radius: 12px;
                padding: 0.95rem 1.15rem;
                color: {TEXT_MUTED};
                font-size: 0.88rem;
                line-height: 1.5;
            }}

            .bms-status-pill {{
                display: inline-flex;
                align-items: center;
                gap: 0.4rem;
                padding: 0.25rem 0.65rem;
                border-radius: 999px;
                font-size: 0.8rem;
                font-weight: 600;
            }}

            .bms-table-wrap {{
                background: {CARD_BG};
                border: 1px solid {CARD_BORDER};
                border-radius: 14px;
                overflow: hidden;
                margin-bottom: 1rem;
            }}

            .bms-table {{
                width: 100%;
                border-collapse: collapse;
                font-size: 0.94rem;
            }}

            .bms-table th {{
                text-align: left;
                padding: 0.85rem 1.15rem;
                font-size: 0.78rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: {TEXT_MUTED};
                background: #0F172A;
                border-bottom: 1px solid {CARD_BORDER};
            }}

            .bms-table td {{
                padding: 0.78rem 1.15rem;
                border-bottom: 1px solid rgba(31, 41, 55, 0.7);
                color: {TEXT_PRIMARY};
                font-variant-numeric: tabular-nums;
            }}

            .bms-table tr:last-child td {{
                border-bottom: none;
            }}

            .bms-table tr:hover td {{
                background: rgba(0, 180, 255, 0.04);
            }}

            .bms-temp-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
                gap: 1rem;
                margin-bottom: 1rem;
            }}

            .bms-welcome {{
                background: {CARD_BG};
                border: 1px solid {CARD_BORDER};
                border-top: 3px solid {ACCENT_BLUE};
                border-radius: 16px;
                padding: 2rem;
                margin-top: 0.5rem;
                margin-bottom: 1.25rem;
            }}

            .bms-welcome h2 {{
                margin: 0 0 0.5rem 0;
                color: {TEXT_PRIMARY};
                font-size: 1.55rem;
            }}

            .bms-welcome p {{
                margin: 0 0 0.9rem 0;
                color: {TEXT_MUTED};
                font-size: 0.95rem;
                line-height: 1.55;
            }}

            .bms-brand {{
                padding: 0.35rem 0 1rem 0;
                border-bottom: 1px solid {CARD_BORDER};
                margin-bottom: 1rem;
            }}

            .bms-brand-title {{
                font-size: 1.2rem;
                font-weight: 700;
                color: {TEXT_PRIMARY};
                margin: 0;
            }}

            .bms-brand-sub {{
                font-size: 0.8rem;
                color: {ACCENT_BLUE};
                font-weight: 600;
                letter-spacing: 0.03em;
                margin: 0.15rem 0 0 0;
            }}

            .bms-chart-card {{
                background: {CARD_BG};
                border: 1px solid {CARD_BORDER};
                border-radius: 14px;
                padding: 1rem 1rem 0.5rem 1rem;
                margin-bottom: 1.25rem;
            }}

            div[data-testid="stButton"] > button {{
                border-radius: 10px;
                font-weight: 600;
            }}

            code {{
                color: #7DD3FC;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _status_badge_html(status: str) -> str:
    color = STATUS_COLORS.get(status, "#94A3B8")
    icon = STATUS_ICONS.get(status, "●")
    safe_status = html.escape(status)
    return (
        f'<span class="bms-status-pill" '
        f'style="background:{color}22; color:{color}; border:1px solid {color}55;">'
        f"{icon} {safe_status}</span>"
    )


def render_sidebar_brand() -> None:
    """Cabecera compacta en la barra lateral."""
    st.markdown(
        """
        <div class="bms-brand">
            <p class="bms-brand-title">⚡ BMS Dashboard</p>
            <p class="bms-brand-sub">ARABA MOTORSPORT · ELECTRÓNICA</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_header(title: str, subtitle: str, dataset: BatteryDataset | None) -> None:
    """Encabezado de sección con indicador visible del origen de los datos."""
    badge_html = ""
    if dataset is not None:
        safe_label = html.escape(dataset.source_label)
        if dataset.source_type == "simulado":
            badge_html = f'<span class="bms-source-badge bms-source-sim">● DATOS SIMULADOS</span>'
        else:
            badge_html = (
                f'<span class="bms-source-badge bms-source-csv">'
                f"● CSV · {safe_label}</span>"
            )

    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    st.markdown(
        f"""
        <div class="bms-header">
            <div>
                <h1 class="bms-title">{safe_title}</h1>
                <p class="bms-subtitle">{safe_subtitle}</p>
            </div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if dataset is not None and dataset.source_type == "simulado":
        st.markdown(
            """
            <div class="bms-sim-banner">
                <strong>Aviso de datos simulados:</strong> las mediciones mostradas son ficticias
                para pruebas sin BMS físico y <strong>no corresponden</strong> a datos reales de la moto.
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_empty_state() -> bool:
    """Muestra la bienvenida inicial y devuelve True si el usuario pide datos simulados."""
    st.markdown(
        """
        <div class="bms-welcome">
            <h2>Bienvenido a BMS Dashboard</h2>
            <p>
                Herramienta sencilla de monitorización de tensiones de celdas y temperaturas
                para el departamento de Electrónica de <strong>Araba Motorsport</strong>.
            </p>
            <p>
                Para empezar, carga el conjunto de <strong>datos simulados</strong> (12 celdas y
                4 sensores de ejemplo) o sube un archivo <code>.csv</code> desde la barra lateral
                con el formato <code>tipo,id,valor,unidad</code>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_btn, col_info = st.columns([1.2, 2.8])
    with col_btn:
        clicked = st.button(
            "⚡ Cargar datos simulados",
            type="primary",
            width="stretch",
        )
    with col_info:
        st.markdown(
            """
            <div class="bms-info-box">
                Ejemplo rápido: <code>celda,C01,3.61,V</code> y
                <code>temperatura,T01,24.4,°C</code>. Consulta el <code>README.md</code>
                para más detalles del formato CSV.
            </div>
            """,
            unsafe_allow_html=True,
        )
    return clicked


def render_kpi_cards(summary: BatterySummary) -> None:
    """Renderiza las 5 tarjetas principales de la funcionalidad F1."""
    status_color = STATUS_COLORS.get(summary.overall_status, "#94A3B8")
    status_icon = STATUS_ICONS.get(summary.overall_status, "●")

    st.markdown(
        f"""
        <div class="bms-kpi-grid">
            <div class="bms-card">
                <div class="bms-card-label">⚡ Tensión total</div>
                <div class="bms-card-value">{summary.total_voltage:.2f}<span class="bms-card-unit">V</span></div>
                <div class="bms-card-note">Suma de las {summary.cell_count} celdas</div>
            </div>
            <div class="bms-card">
                <div class="bms-card-label">🔋 Tensión media</div>
                <div class="bms-card-value">{summary.avg_voltage:.2f}<span class="bms-card-unit">V</span></div>
                <div class="bms-card-note">Media por celda</div>
            </div>
            <div class="bms-card">
                <div class="bms-card-label">🌡️ Temperatura media</div>
                <div class="bms-card-value">{summary.avg_temperature:.1f}<span class="bms-card-unit">°C</span></div>
                <div class="bms-card-note">{summary.sensor_count} sensores activos</div>
            </div>
            <div class="bms-card">
                <div class="bms-card-label">🔢 Celdas monitorizadas</div>
                <div class="bms-card-value">{summary.cell_count}</div>
                <div class="bms-card-note">Registros de tipo celda</div>
            </div>
            <div class="bms-card" style="border-top-color:{status_color};">
                <div class="bms-card-label">🛡️ Estado general</div>
                <div class="bms-card-value" style="color:{status_color}; font-size:1.55rem; padding-top:0.2rem;">
                    {status_icon} {html.escape(summary.overall_status)}
                </div>
                <div class="bms-card-note">Evaluado según umbrales orientativos</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="bms-info-box">
            <strong>Referencia orientativa de estado (solo visualización):</strong>
            celdas normales entre <code>{VOLTAGE_NORMAL_MIN:.2f} V</code> y
            <code>{VOLTAGE_NORMAL_MAX:.2f} V</code>; temperaturas normales entre
            <code>{TEMP_NORMAL_MIN:.1f} °C</code> y <code>{TEMP_NORMAL_MAX:.1f} °C</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_cells_table(cells_df: pd.DataFrame) -> None:
    """Renderiza la tabla de monitorización individual de celdas (F2)."""
    rows_html = []
    for row in cells_df.itertuples(index=False):
        safe_id = html.escape(str(row.id))
        badge = _status_badge_html(str(row.estado))
        rows_html.append(
            f"<tr>"
            f"<td><strong>{safe_id}</strong></td>"
            f"<td>{float(row.valor):.2f} V</td>"
            f"<td>{badge}</td>"
            f"</tr>"
        )

    table_body = "\n".join(rows_html)
    st.markdown(
        f"""
        <div class="bms-table-wrap">
            <table class="bms-table">
                <thead>
                    <tr>
                        <th>Celda</th>
                        <th>Tensión medida</th>
                        <th>Estado</th>
                    </tr>
                </thead>
                <tbody>
                    {table_body}
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_temperature_cards(temps_df: pd.DataFrame) -> None:
    """Renderiza las tarjetas de los sensores de temperatura (F3)."""
    cards_html = []
    for row in temps_df.itertuples(index=False):
        safe_id = html.escape(str(row.id))
        status = str(row.estado)
        color = STATUS_COLORS.get(status, ACCENT_BLUE)
        badge = _status_badge_html(status)
        cards_html.append(
            f"""
            <div class="bms-card" style="border-top-color:{color};">
                <div class="bms-card-label">🌡️ Sensor {safe_id}</div>
                <div class="bms-card-value">{float(row.valor):.1f}<span class="bms-card-unit">°C</span></div>
                <div style="margin-top:0.75rem;">{badge}</div>
            </div>
            """
        )

    st.markdown(
        f'<div class="bms-temp-grid">{"".join(cards_html)}</div>',
        unsafe_allow_html=True,
    )


def _apply_dark_chart_layout(
    fig: go.Figure,
    title: str,
    x_title: str,
    y_title: str,
    y_range: list[float] | None = None,
) -> go.Figure:
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=17, color=TEXT_PRIMARY),
            x=0.02,
            xanchor="left",
        ),
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        font=dict(color=TEXT_MUTED, family="sans-serif"),
        margin=dict(l=55, r=25, t=60, b=50),
        height=390,
        showlegend=False,
        xaxis=dict(
            title=dict(text=x_title, font=dict(color=TEXT_MUTED, size=13)),
            tickfont=dict(color=TEXT_PRIMARY),
            showgrid=False,
            linecolor=CARD_BORDER,
        ),
        yaxis=dict(
            title=dict(text=y_title, font=dict(color=TEXT_MUTED, size=13)),
            tickfont=dict(color=TEXT_PRIMARY),
            gridcolor="rgba(148, 163, 184, 0.12)",
            zerolinecolor=CARD_BORDER,
            range=y_range,
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor=ACCENT_BLUE,
            font=dict(color=TEXT_PRIMARY, size=13),
        ),
    )
    return fig


def build_voltage_chart(cells_df: pd.DataFrame) -> go.Figure:
    """Construye la gráfica interactiva de tensiones de celdas (V)."""
    colors = [
        CHART_BAR_COLORS.get(str(status), ACCENT_BLUE)
        for status in cells_df["estado"]
    ]
    min_v = float(cells_df["valor"].min())
    max_v = float(cells_df["valor"].max())
    avg_v = float(cells_df["valor"].mean())

    # Rango cómodo alrededor de los valores reales para apreciar diferencias entre celdas
    y_min = max(0.0, min(VOLTAGE_NORMAL_MIN - 0.15, min_v - 0.2))
    y_max = max(VOLTAGE_NORMAL_MAX + 0.15, max_v + 0.2)

    fig = go.Figure(
        data=[
            go.Bar(
                x=cells_df["id"].tolist(),
                y=cells_df["valor"].tolist(),
                marker=dict(color=colors, line=dict(width=0)),
                text=[f"{v:.2f} V" for v in cells_df["valor"]],
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=11),
                customdata=cells_df["estado"].tolist(),
                hovertemplate=(
                    "<b>Celda %{x}</b><br>"
                    "Tensión: %{y:.2f} V<br>"
                    "Estado: %{customdata}<extra></extra>"
                ),
            )
        ]
    )

    fig.add_hline(
        y=avg_v,
        line_dash="dash",
        line_color="rgba(241, 245, 249, 0.45)",
        line_width=1.5,
        annotation_text=f"Media: {avg_v:.2f} V",
        annotation_position="top right",
        annotation_font=dict(color=TEXT_MUTED, size=11),
    )

    return _apply_dark_chart_layout(
        fig=fig,
        title="Tensiones por celda (V)",
        x_title="Identificador de celda",
        y_title="Tensión (V)",
        y_range=[round(y_min, 2), round(y_max, 2)],
    )


def build_temperature_chart(temps_df: pd.DataFrame) -> go.Figure:
    """Construye la gráfica interactiva de temperaturas por sensor (°C)."""
    colors = [
        CHART_BAR_COLORS.get(str(status), ACCENT_BLUE)
        for status in temps_df["estado"]
    ]
    min_t = float(temps_df["valor"].min())
    max_t = float(temps_df["valor"].max())
    avg_t = float(temps_df["valor"].mean())

    y_min = min(0.0, min_t - 5.0)
    y_max = max(35.0, max_t + 6.0)

    fig = go.Figure(
        data=[
            go.Bar(
                x=temps_df["id"].tolist(),
                y=temps_df["valor"].tolist(),
                marker=dict(color=colors, line=dict(width=0)),
                text=[f"{t:.1f} °C" for t in temps_df["valor"]],
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=11),
                customdata=temps_df["estado"].tolist(),
                hovertemplate=(
                    "<b>Sensor %{x}</b><br>"
                    "Temperatura: %{y:.1f} °C<br>"
                    "Estado: %{customdata}<extra></extra>"
                ),
            )
        ]
    )

    fig.add_hline(
        y=avg_t,
        line_dash="dash",
        line_color="rgba(241, 245, 249, 0.45)",
        line_width=1.5,
        annotation_text=f"Media: {avg_t:.1f} °C",
        annotation_position="top right",
        annotation_font=dict(color=TEXT_MUTED, size=11),
    )

    return _apply_dark_chart_layout(
        fig=fig,
        title="Temperaturas por sensor (°C)",
        x_title="Identificador de sensor",
        y_title="Temperatura (°C)",
        y_range=[round(y_min, 1), round(y_max, 1)],
    )
