"""SQLite persistence for the historical CSV and new survey responses."""

from __future__ import annotations

import hashlib
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Generator, cast

import numpy as np
import pandas as pd

from .config import (
    CSV_PATH,
    DB_PATH,
    SURVEY_SOURCE,
    STATIC_SOURCE,
    THRESHOLD,
)
from .pipeline import load_raw_data, predict_frame, prepare_static_data
from .schema import DB_COLUMNS, FEATURES

FEATURE_COLUMNS = list(DB_COLUMNS)
RESPONSE_COLUMNS = [
    "source",
    "created_at",
    "csv_row",
    *FEATURE_COLUMNS,
    "actual_target",
    "in_scope",
    "in_model_cohort",
    "exclusion_reason",
    "dropout_prob",
    "predicted_label",
    "confidence",
    "threshold",
    "model_version",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    created_at TEXT NOT NULL,
    csv_row INTEGER,
    marital_status TEXT,
    application_mode TEXT,
    course TEXT,
    mother_occupation TEXT,
    father_occupation TEXT,
    gender REAL,
    age_at_enrollment REAL,
    international REAL,
    displaced REAL,
    educational_special_needs REAL,
    application_order REAL,
    previous_qualification REAL,
    previous_qualification_grade REAL,
    admission_grade REAL,
    daytime_evening_attendance REAL,
    mother_qualification REAL,
    father_qualification REAL,
    scholarship_holder REAL,
    debtor REAL,
    tuition_fees_up_to_date REAL,
    s1_credited REAL,
    s1_enrolled REAL,
    s1_evaluations REAL,
    s1_approved REAL,
    s1_grade REAL,
    s1_without_evaluations REAL,
    s2_credited REAL,
    s2_without_evaluations REAL,
    actual_target INTEGER,
    in_scope INTEGER NOT NULL DEFAULT 1,
    in_model_cohort INTEGER NOT NULL DEFAULT 1,
    exclusion_reason TEXT,
    dropout_prob REAL NOT NULL,
    predicted_label INTEGER NOT NULL,
    confidence REAL NOT NULL,
    threshold REAL NOT NULL DEFAULT 0.5,
    model_version TEXT
);
CREATE INDEX IF NOT EXISTS idx_responses_source ON responses(source);
CREATE INDEX IF NOT EXISTS idx_responses_prob ON responses(dropout_prob);
CREATE INDEX IF NOT EXISTS idx_responses_created ON responses(created_at);
CREATE TABLE IF NOT EXISTS app_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(db_path: Path | str | None = None) -> sqlite3.Connection:
    path = Path(db_path or DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=5000")
    return conn


@contextmanager
def session(db_path: Path | str | None = None) -> Generator[sqlite3.Connection, None, None]:
    conn = connect(db_path)
    try:
        yield conn
    finally:
        conn.close()


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def get_meta(conn: sqlite3.Connection, key: str) -> str | None:
    row = conn.execute("SELECT value FROM app_meta WHERE key = ?", (key,)).fetchone()
    return None if row is None else str(row["value"])


def set_meta(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        "INSERT INTO app_meta(key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, value),
    )


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _db_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, float) and np.isnan(value):
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, (np.bool_,)):
        return int(value)
    if pd.isna(value):
        return None
    return value


def _feature_payload(record: dict[str, Any] | pd.Series) -> dict[str, Any]:
    return {key: _db_value(record.get(key)) for key in FEATURE_COLUMNS}


def _insert_rows(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> None:
    placeholders = ", ".join("?" for _ in RESPONSE_COLUMNS)
    columns = ", ".join(RESPONSE_COLUMNS)
    payload = [tuple(row.get(col) for col in RESPONSE_COLUMNS) for row in rows]
    conn.executemany(
        f"INSERT INTO responses ({columns}) VALUES ({placeholders})",
        payload,
    )


def _static_rows(artifacts: Any) -> tuple[list[dict[str, Any]], str]:
    raw = load_raw_data(CSV_PATH)
    prepared = prepare_static_data(raw)
    scored = predict_frame(prepared, artifacts.model, artifacts.encoder, threshold=THRESHOLD)
    created_at = utc_now()
    model_version = str(artifacts.report.get("files", {}).get("model_sha256", ""))[:16]
    rows: list[dict[str, Any]] = []
    for record in scored.to_dict("records"):
        feature_values = {
            feature.key: record.get(feature.model_name) for feature in FEATURES
        }
        payload: dict[str, Any] = {
            "source": STATIC_SOURCE,
            "created_at": created_at,
            "csv_row": int(record["csv_row"]) if pd.notna(record.get("csv_row")) else None,
            **_feature_payload(feature_values),
            "actual_target": int(record["actual_target"]),
            "in_scope": int(bool(record["in_scope"])),
            "in_model_cohort": int(bool(record["in_model_cohort"])),
            "exclusion_reason": record.get("exclusion_reason") or None,
            "dropout_prob": float(record["dropout_prob"]),
            "predicted_label": int(record["predicted_label"]),
            "confidence": float(record["confidence"]),
            "threshold": THRESHOLD,
            "model_version": model_version,
        }
        rows.append(payload)
    return rows, created_at


def ensure_database(
    db_path: Path | str | None = None,
    artifacts: Any | None = None,
) -> None:
    """Create the DB and seed every static CSV row once per data/model version."""
    if artifacts is None:
        from .artifacts import get_artifacts

        artifacts = get_artifacts()

    csv_hash = file_sha256(CSV_PATH)
    model_hash = str(artifacts.report.get("files", {}).get("model_sha256", ""))

    with session(db_path) as conn:
        init_schema(conn)
        stored_csv = get_meta(conn, "static_csv_sha256")
        stored_model = get_meta(conn, "static_model_sha256")
        seeded = get_meta(conn, "static_seeded_at")
        if seeded and stored_csv == csv_hash and stored_model == model_hash:
            return

        conn.execute("BEGIN IMMEDIATE")
        try:
            stored_csv = get_meta(conn, "static_csv_sha256")
            stored_model = get_meta(conn, "static_model_sha256")
            seeded = get_meta(conn, "static_seeded_at")
            if seeded and stored_csv == csv_hash and stored_model == model_hash:
                conn.commit()
                return
            conn.execute("DELETE FROM responses WHERE source = ?", (STATIC_SOURCE,))
            rows, created_at = _static_rows(artifacts)
            _insert_rows(conn, rows)
            set_meta(conn, "static_csv_sha256", csv_hash)
            set_meta(conn, "static_model_sha256", model_hash)
            set_meta(conn, "static_seeded_at", created_at)
            set_meta(conn, "static_rows", str(len(rows)))
            set_meta(conn, "model_version", model_hash[:16])
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def insert_survey(
    values: dict[str, Any],
    prediction: dict[str, Any],
    artifacts: Any,
    *,
    in_scope: bool = True,
    in_model_cohort: bool = True,
    exclusion_reason: str | None = None,
    db_path: Path | str | None = None,
) -> int:
    model_version = str(artifacts.report.get("files", {}).get("model_sha256", ""))[:16]
    payload = {
        "source": SURVEY_SOURCE,
        "created_at": utc_now(),
        "csv_row": None,
        **_feature_payload(values),
        "actual_target": None,
        "in_scope": int(in_scope),
        "in_model_cohort": int(in_model_cohort),
        "exclusion_reason": exclusion_reason,
        "dropout_prob": float(prediction["dropout_prob"]),
        "predicted_label": int(prediction["predicted_label"]),
        "confidence": float(prediction["confidence"]),
        "threshold": THRESHOLD,
        "model_version": model_version,
    }
    with session(db_path) as conn:
        init_schema(conn)
        placeholders = ", ".join("?" for _ in RESPONSE_COLUMNS)
        columns = ", ".join(RESPONSE_COLUMNS)
        cursor = conn.execute(
            f"INSERT INTO responses ({columns}) VALUES ({placeholders})",
            tuple(payload.get(col) for col in RESPONSE_COLUMNS),
        )
        conn.commit()
        last_id = cursor.lastrowid
        if last_id is None:
            raise RuntimeError("SQLite no devolvió el identificador del registro insertado.")
        return int(last_id)


def _filtered_query(
    *,
    cohort_only: bool = True,
    source: str = "todas",
    courses: list[str] | None = None,
    high_risk_only: bool = False,
    limit: int | None = None,
) -> tuple[str, list[Any]]:
    where: list[str] = []
    params: list[Any] = []
    if cohort_only:
        where.append("in_model_cohort = 1")
    if source == "historico":
        where.append("source = ?")
        params.append(STATIC_SOURCE)
    elif source == "encuestas":
        where.append("source = ?")
        params.append(SURVEY_SOURCE)
    if courses:
        placeholders = ", ".join("?" for _ in courses)
        where.append(f"course IN ({placeholders})")
        params.extend(courses)
    if high_risk_only:
        where.append("predicted_label = 1")
    sql = "SELECT * FROM responses"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC"
    if limit:
        sql += " LIMIT ?"
        params.append(int(limit))
    return sql, params


def load_responses(
    *,
    cohort_only: bool = True,
    source: str = "todas",
    courses: list[str] | None = None,
    high_risk_only: bool = False,
    db_path: Path | str | None = None,
) -> pd.DataFrame:
    sql, params = _filtered_query(
        cohort_only=cohort_only,
        source=source,
        courses=courses,
        high_risk_only=high_risk_only,
    )
    with session(db_path) as conn:
        init_schema(conn)
        return pd.read_sql_query(sql, conn, params=params)


def load_recent_surveys(
    limit: int = 8, db_path: Path | str | None = None
) -> pd.DataFrame:
    with session(db_path) as conn:
        init_schema(conn)
        return pd.read_sql_query(
            "SELECT * FROM responses WHERE source = ? ORDER BY id DESC LIMIT ?",
            cast(Any, conn),
            params=[SURVEY_SOURCE, int(limit)],
        )


def load_response(response_id: int, db_path: Path | str | None = None) -> pd.Series | None:
    with session(db_path) as conn:
        init_schema(conn)
        row = pd.read_sql_query(
            "SELECT * FROM responses WHERE id = ?",
            cast(Any, conn),
            params=[int(response_id)],
        )
    if row.empty:
        return None
    return row.iloc[0]


def total_counts(db_path: Path | str | None = None) -> dict[str, int]:
    with session(db_path) as conn:
        init_schema(conn)
        rows = conn.execute(
            "SELECT source, COUNT(*) AS n FROM responses GROUP BY source"
        ).fetchall()
        cohort = conn.execute(
            "SELECT COUNT(*) AS n FROM responses WHERE in_model_cohort = 1"
        ).fetchone()
    counts = {str(row["source"]): int(row["n"]) for row in rows}
    counts["total"] = sum(counts.values())
    counts["cohort"] = int(cohort["n"]) if cohort else 0
    return counts


def list_courses(db_path: Path | str | None = None) -> list[str]:
    with session(db_path) as conn:
        init_schema(conn)
        rows = conn.execute(
            "SELECT DISTINCT course FROM responses WHERE course IS NOT NULL ORDER BY course"
        ).fetchall()
    return [str(row["course"]) for row in rows]


def database_meta(db_path: Path | str | None = None) -> dict[str, str]:
    with session(db_path) as conn:
        init_schema(conn)
        rows = conn.execute("SELECT key, value FROM app_meta").fetchall()
    return {str(row["key"]): str(row["value"]) for row in rows}