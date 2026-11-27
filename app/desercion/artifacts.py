"""Load the trained model, fitted encoder and evaluation report once per process."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import joblib

from .config import ENCODER_PATH, MODEL_PATH, REPORT_PATH
from .schema import MODEL_INPUT_COLUMNS


@dataclass(frozen=True)
class Artifacts:
    model: Any
    encoder: Any
    report: dict[str, Any]
    categories: dict[str, list[str]]

    @property
    def model_name(self) -> str:
        return type(self.model).__name__

    @property
    def feature_count(self) -> int:
        return int(getattr(self.model, "n_features_in_", 28))


@lru_cache(maxsize=1)
def get_artifacts() -> Artifacts:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"No se encontró el modelo: {MODEL_PATH}")
    if not ENCODER_PATH.exists():
        raise FileNotFoundError(
            f"No se encontró el target encoder: {ENCODER_PATH}. "
            "Ejecuta `uv run python scripts/build_artifacts.py`."
        )
    if not REPORT_PATH.exists():
        raise FileNotFoundError(
            f"No se encontró el informe del modelo: {REPORT_PATH}. "
            "Ejecuta `uv run python scripts/build_artifacts.py`."
        )

    model = joblib.load(MODEL_PATH)
    encoder = joblib.load(ENCODER_PATH)
    with REPORT_PATH.open("r", encoding="utf-8") as fh:
        report = json.load(fh)

    feature_names = list(getattr(model, "feature_names_in_", []))
    expected = list(MODEL_INPUT_COLUMNS)
    if feature_names and feature_names != expected:
        raise ValueError(
            "El modelo no coincide con el esquema de variables de la app: "
            f"{feature_names} != {expected}"
        )
    if getattr(model, "n_features_in_", len(expected)) != len(expected):
        raise ValueError("El modelo no espera las 28 variables del esquema.")

    categories = {
        name: [str(v) for v in values]
        for name, values in zip(
            getattr(encoder, "feature_names_in_", []),
            getattr(encoder, "categories_", []),
            strict=False,
        )
    }
    return Artifacts(model=model, encoder=encoder, report=report, categories=categories)