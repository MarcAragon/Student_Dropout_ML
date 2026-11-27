"""Runtime paths and settings."""

from __future__ import annotations

import os
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = APP_ROOT / "data"
ARTIFACTS_DIR = APP_ROOT / "artifacts"
STORAGE_DIR = Path(os.getenv("DESERCION_STORAGE_DIR", APP_ROOT / "storage"))

CSV_PATH = Path(os.getenv("DESERCION_CSV_PATH", DATA_DIR / "data.csv"))
MODEL_PATH = ARTIFACTS_DIR / "modelo_xgboost.joblib"
ENCODER_PATH = ARTIFACTS_DIR / "target_encoder.joblib"
REPORT_PATH = ARTIFACTS_DIR / "model_report.json"
DB_PATH = Path(os.getenv("DESERCION_DB_PATH", STORAGE_DIR / "app.db"))

THRESHOLD = 0.5
STATIC_SOURCE = "static"
SURVEY_SOURCE = "encuesta"
TARGET_LABELS = {0: "Permanencia probable", 1: "Riesgo de deserción"}
TARGET_SHORT = {0: "Permanencia", 1: "Deserción"}

ADMIN_USER = os.getenv("DESERCION_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("DESERCION_ADMIN_PASSWORD", "admin")
IS_DEFAULT_ADMIN = ADMIN_USER == "admin" and ADMIN_PASSWORD == "admin"

APP_NAME = "Observatorio de permanencia"
APP_SUBTITLE = "Predicción de riesgo de deserción estudiantil"