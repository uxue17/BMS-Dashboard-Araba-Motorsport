"""Gestión y validación de datos para BMS Dashboard.

Este módulo no depende de Streamlit ni de Plotly para mantener una separación
clara entre la lógica de datos y la interfaz gráfica.
"""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO, StringIO
from pathlib import Path
import math
import re
from typing import Any

import pandas as pd

# Ruta al archivo de datos simulados de referencia del repositorio
EXAMPLE_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "example_data.csv"

REQUIRED_COLUMNS = ("tipo", "id", "valor", "unidad")

# Umbrales orientativos de visualización (referencia educativa Li-ion).
# NO representan límites oficiales ni lógica de seguridad del BMS real.
VOLTAGE_NORMAL_MIN = 3.30
VOLTAGE_NORMAL_MAX = 4.10
VOLTAGE_WARN_MIN = 3.00
VOLTAGE_WARN_MAX = 4.20

TEMP_NORMAL_MIN = 10.0
TEMP_NORMAL_MAX = 40.0
TEMP_WARN_MIN = 0.0
TEMP_WARN_MAX = 50.0

STATUS_NORMAL = "Normal"
STATUS_WARNING = "Advertencia"
STATUS_ALERT = "Alerta"

_STATUS_SEVERITY = {
    STATUS_NORMAL: 0,
    STATUS_WARNING: 1,
    STATUS_ALERT: 2,
}

_VALID_VOLTAGE_UNITS = {"v"}
_VALID_TEMP_UNITS = {"c", "°c"}


class DataValidationError(ValueError):
    """Error de validación legible para archivos CSV del dashboard."""


@dataclass(frozen=True)
class BatteryDataset:
    """Conjunto validado de mediciones de celdas y temperaturas."""

    cells_df: pd.DataFrame
    temps_df: pd.DataFrame
    source_type: str  # "simulado" o "csv"
    source_label: str


@dataclass(frozen=True)
class BatterySummary:
    """Métricas principales mostradas en el panel principal."""

    total_voltage: float
    avg_voltage: float
    avg_temperature: float
    cell_count: int
    sensor_count: int
    overall_status: str


def _natural_sort_key(identifier: str) -> list[Any]:
    """Permite ordenar identificadores como C2 antes que C10."""
    parts = re.split(r"(\d+)", str(identifier))
    return [int(part) if part.isdigit() else part.lower() for part in parts]


def evaluate_voltage_status(voltage: float) -> str:
    """Evalúa el estado visual de la tensión de una celda (V)."""
    if VOLTAGE_NORMAL_MIN <= voltage <= VOLTAGE_NORMAL_MAX:
        return STATUS_NORMAL
    if VOLTAGE_WARN_MIN <= voltage <= VOLTAGE_WARN_MAX:
        return STATUS_WARNING
    return STATUS_ALERT


def evaluate_temperature_status(temperature: float) -> str:
    """Evalúa el estado visual de la temperatura de un sensor (°C)."""
    if TEMP_NORMAL_MIN <= temperature <= TEMP_NORMAL_MAX:
        return STATUS_NORMAL
    if TEMP_WARN_MIN <= temperature <= TEMP_WARN_MAX:
        return STATUS_WARNING
    return STATUS_ALERT


def evaluate_overall_status(statuses: list[str]) -> str:
    """Devuelve el estado más severo entre todas las mediciones."""
    if not statuses:
        return STATUS_ALERT
    return max(statuses, key=lambda status: _STATUS_SEVERITY.get(status, 2))


def _read_raw_csv(raw_source: str | Path | bytes | BytesIO | StringIO) -> pd.DataFrame:
    """Lee un CSV desde ruta o flujo de memoria manejando errores comunes."""
    try:
        if isinstance(raw_source, (str, Path)):
            path = Path(raw_source)
            if not path.exists():
                raise DataValidationError(f"No se encontró el archivo: {path.name}")
            return pd.read_csv(path, encoding="utf-8-sig")

        if isinstance(raw_source, bytes):
            if not raw_source.strip():
                raise DataValidationError("El archivo CSV está vacío.")
            return pd.read_csv(BytesIO(raw_source), encoding="utf-8-sig")

        if hasattr(raw_source, "seek"):
            raw_source.seek(0)
        return pd.read_csv(raw_source, encoding="utf-8-sig")
    except DataValidationError:
        raise
    except UnicodeDecodeError as exc:
        raise DataValidationError(
            "El archivo CSV no está codificado en UTF-8 válido."
        ) from exc
    except pd.errors.EmptyDataError as exc:
        raise DataValidationError("El archivo CSV está vacío.") from exc
    except Exception as exc:
        raise DataValidationError(
            f"No se pudo leer el archivo CSV. Comprueba el formato separado por comas ({exc})."
        ) from exc


def parse_bms_csv(
    raw_source: str | Path | bytes | BytesIO | StringIO,
    source_type: str,
    source_label: str,
) -> BatteryDataset:
    """Valida y transforma un CSV en un BatteryDataset listo para visualizar."""
    df = _read_raw_csv(raw_source)

    if df.empty:
        raise DataValidationError("El archivo CSV no contiene filas de datos.")

    # Normalizar nombres de columnas (sin espacios y en minúsculas)
    df.columns = [str(col).strip().lower() for col in df.columns]

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        missing_str = ", ".join(missing_columns)
        expected_str = ", ".join(REQUIRED_COLUMNS)
        raise DataValidationError(
            f"Faltan columnas obligatorias ({missing_str}). "
            f"Formato esperado: {expected_str}."
        )

    cleaned = df.loc[:, list(REQUIRED_COLUMNS)].copy()

    # Normalizar campos de texto
    for text_col in ("tipo", "id", "unidad"):
        cleaned[text_col] = cleaned[text_col].astype("string").str.strip()

    if cleaned["tipo"].isna().any() or (cleaned["tipo"] == "").any():
        raise DataValidationError("Hay filas con la columna 'tipo' vacía.")

    cleaned["tipo"] = cleaned["tipo"].str.lower()
    invalid_types = sorted(set(cleaned["tipo"]) - {"celda", "temperatura"})
    if invalid_types:
        invalid_str = ", ".join(invalid_types)
        raise DataValidationError(
            f"Valores no válidos en 'tipo': {invalid_str}. "
            "Usa únicamente 'celda' o 'temperatura'."
        )

    if cleaned["id"].isna().any() or (cleaned["id"] == "").any():
        raise DataValidationError("Hay filas con la columna 'id' vacía.")

    if cleaned["unidad"].isna().any() or (cleaned["unidad"] == "").any():
        raise DataValidationError("Hay filas con la columna 'unidad' vacía.")

    # Convertir valores a número y comprobar que sean finitos
    numeric_values = pd.to_numeric(cleaned["valor"], errors="coerce")
    if numeric_values.isna().any() or not numeric_values.map(math.isfinite).all():
        raise DataValidationError(
            "La columna 'valor' debe contener únicamente números finitos (usa punto decimal '.')."
        )
    cleaned["valor"] = numeric_values.astype(float)

    # Validar duplicados por tipo e identificador
    if cleaned.duplicated(subset=["tipo", "id"]).any():
        dups = cleaned.loc[cleaned.duplicated(subset=["tipo", "id"], keep=False), "id"]
        dup_list = ", ".join(sorted(set(dups.astype(str))))
        raise DataValidationError(
            f"Se encontraron identificadores duplicados: {dup_list}."
        )

    cells_df = cleaned[cleaned["tipo"] == "celda"].copy()
    temps_df = cleaned[cleaned["tipo"] == "temperatura"].copy()

    if cells_df.empty:
        raise DataValidationError(
            "El archivo CSV debe incluir al menos una fila con tipo 'celda'."
        )
    if temps_df.empty:
        raise DataValidationError(
            "El archivo CSV debe incluir al menos una fila con tipo 'temperatura'."
        )

    # Validar unidades según tipo
    invalid_v_units = sorted(set(cells_df["unidad"].str.lower()) - _VALID_VOLTAGE_UNITS)
    if invalid_v_units:
        raise DataValidationError(
            f"Unidad no válida para celdas: {', '.join(invalid_v_units)}. Usa 'V'."
        )

    invalid_t_units = sorted(set(temps_df["unidad"].str.lower()) - _VALID_TEMP_UNITS)
    if invalid_t_units:
        raise DataValidationError(
            f"Unidad no válida para temperaturas: {', '.join(invalid_t_units)}. Usa '°C' o 'C'."
        )

    # Unificar etiquetas de unidad y calcular estado visual por fila
    cells_df["unidad"] = "V"
    cells_df["id"] = cells_df["id"].astype(str)
    cells_df["estado"] = cells_df["valor"].map(evaluate_voltage_status)
    cells_df = cells_df.sort_values(by="id", key=lambda s: s.map(_natural_sort_key)).reset_index(drop=True)

    temps_df["unidad"] = "°C"
    temps_df["id"] = temps_df["id"].astype(str)
    temps_df["estado"] = temps_df["valor"].map(evaluate_temperature_status)
    temps_df = temps_df.sort_values(by="id", key=lambda s: s.map(_natural_sort_key)).reset_index(drop=True)

    return BatteryDataset(
        cells_df=cells_df,
        temps_df=temps_df,
        source_type=source_type,
        source_label=source_label,
    )


def load_simulated_data() -> BatteryDataset:
    """Carga el conjunto de datos simulados desde data/example_data.csv."""
    return parse_bms_csv(
        raw_source=EXAMPLE_DATA_PATH,
        source_type="simulado",
        source_label="Datos simulados (example_data.csv)",
    )


def compute_summary(dataset: BatteryDataset) -> BatterySummary:
    """Calcula las métricas del panel principal a partir de un BatteryDataset."""
    total_voltage = float(dataset.cells_df["valor"].sum())
    avg_voltage = float(dataset.cells_df["valor"].mean())
    avg_temperature = float(dataset.temps_df["valor"].mean())
    cell_count = int(len(dataset.cells_df))
    sensor_count = int(len(dataset.temps_df))

    all_statuses = (
        dataset.cells_df["estado"].tolist() + dataset.temps_df["estado"].tolist()
    )
    overall_status = evaluate_overall_status(all_statuses)

    return BatterySummary(
        total_voltage=total_voltage,
        avg_voltage=avg_voltage,
        avg_temperature=avg_temperature,
        cell_count=cell_count,
        sensor_count=sensor_count,
        overall_status=overall_status,
    )
